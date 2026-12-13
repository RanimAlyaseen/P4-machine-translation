"""Compare translation routes on matched inputs and hardware; save no translations."""
import argparse
import csv
import hashlib
import json
import random
import statistics
import time
from contextlib import nullcontext
from pathlib import Path

import peft
import torch
import transformers
from peft import PeftModel
from transformers import AutoModelForSeq2SeqLM, AutoTokenizer

LANGUAGES = {'fa_ko': ('pes_Arab', 'kor_Hang'), 'ko_fa': ('kor_Hang', 'pes_Arab')}
SPLITS = ('in_domain', 'cross_domain', 'flores_devtest')
SYSTEMS = ('B1', 'B2', 'E1', 'E2')


def sha256(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def sample_rows(path, size, seed):
    with Path(path).open(encoding='utf-8', newline='') as f:
        rows = list(csv.DictReader(f))
    if not rows or any(not r.get('sample_id') or not r.get('source') or not r.get('target') for r in rows):
        raise ValueError('Input rows require sample_id, source and target')
    if len({r['sample_id'] for r in rows}) != len(rows) or size < 1 or size > len(rows):
        raise ValueError('Duplicate IDs or invalid sample size')
    return random.Random(seed).sample(rows, size)


def experiment_order(seed, repeat):
    order = list(SYSTEMS)
    random.Random(seed + repeat).shuffle(order)
    return order


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--base-model', required=True)
    p.add_argument('--e1-adapter', required=True)
    p.add_argument('--e2-adapter', required=True)
    p.add_argument('--data-root', required=True)
    p.add_argument('--output-dir', required=True)
    p.add_argument('--sample-size', type=int, default=48)
    p.add_argument('--repeats', type=int, default=3)
    p.add_argument('--batch-size', type=int, default=4)
    p.add_argument('--seed', type=int, default=42)
    args = p.parse_args()
    if not torch.cuda.is_available():
        raise RuntimeError('A CUDA GPU is required for the matched benchmark')
    if args.repeats < 1 or args.batch_size < 1:
        raise ValueError('repeats and batch size must be positive')
    output = Path(args.output_dir)
    if output.exists() and any(output.iterdir()):
        raise ValueError('Use a fresh private output directory')
    output.mkdir(parents=True, exist_ok=True)
    data_root = Path(args.data_root) / 'processed' / 'standard'
    selected = {split: sample_rows(data_root / f'test_{split}.csv', args.sample_size, args.seed + i)
                for i, split in enumerate(SPLITS)}
    # Private manifest enables exact reproduction; never upload IDs publicly.
    (output / 'sample_manifest_PRIVATE.json').write_text(json.dumps({s: [r['sample_id'] for r in rows] for s, rows in selected.items()}, indent=2), encoding='utf-8')
    tokenizer = AutoTokenizer.from_pretrained(args.base_model, local_files_only=True)
    base = AutoModelForSeq2SeqLM.from_pretrained(args.base_model, local_files_only=True, torch_dtype=torch.float32)
    model = PeftModel.from_pretrained(base, args.e1_adapter, adapter_name='E1', is_trainable=False)
    model.load_adapter(args.e2_adapter, adapter_name='E2', is_trainable=False)
    model.to('cuda').eval()
    torch.cuda.reset_peak_memory_stats()

    def translate(texts, source, target):
        tokenizer.src_lang, tokenizer.tgt_lang = source, target
        encoded = tokenizer(texts, padding=True, truncation=True, max_length=512, return_tensors='pt').to('cuda')
        torch.cuda.synchronize()
        start = time.perf_counter()
        with torch.inference_mode():
            result = model.generate(**encoded, max_new_tokens=128, num_beams=4, do_sample=False,
                                    length_penalty=1.0, forced_bos_token_id=tokenizer.convert_tokens_to_ids(target))
        torch.cuda.synchronize()
        generation_seconds = time.perf_counter() - start
        return tokenizer.batch_decode(result, skip_special_tokens=True), generation_seconds

    def one_batch(system, texts, direction):
        src, tgt = LANGUAGES[direction]
        torch.cuda.synchronize()
        start = time.perf_counter()
        if system == 'B2':
            middle, leg1 = translate(texts, src, 'eng_Latn')
            _, leg2 = translate(middle, 'eng_Latn', tgt)
            generation_seconds = leg1 + leg2
        else:
            _, generation_seconds = translate(texts, src, tgt)
        torch.cuda.synchronize()
        return time.perf_counter() - start, generation_seconds

    records = []
    for rep in range(args.repeats):
        for system in experiment_order(args.seed, rep):
            if system in ('E1', 'E2'):
                model.set_adapter(system)
                context = nullcontext()
            else:
                context = model.disable_adapter()
            with context:
                for direction in LANGUAGES:
                    for split in SPLITS:
                        rows = selected[split]
                        texts = [r['source'] if direction == 'fa_ko' else r['target'] for r in rows]
                        # One untimed batch per system, direction and split; include both legs.
                        one_batch(system, texts[:args.batch_size], direction)
                        e2e = generation = 0.0
                        for offset in range(0, len(texts), args.batch_size):
                            elapsed, gen = one_batch(system, texts[offset:offset + args.batch_size], direction)
                            e2e += elapsed
                            generation += gen
                        records.append({'repeat': rep + 1, 'system': system, 'direction': direction, 'split': split,
                                        'sentences': len(texts), 'batches': (len(texts) + args.batch_size - 1) // args.batch_size,
                                        'generation_seconds': generation, 'end_to_end_seconds': e2e,
                                        'sentences_per_second': len(texts) / e2e})
                        (output / 'partial_records_PRIVATE.json').write_text(json.dumps(records, indent=2), encoding='utf-8')
                        print(f'Completed repeat={rep + 1} system={system} direction={direction} split={split}', flush=True)
    summary = []
    for system in SYSTEMS:
        for direction in LANGUAGES:
            for split in SPLITS:
                group = [r for r in records if (r['system'], r['direction'], r['split']) == (system, direction, split)]
                summary.append({'system': system, 'direction': direction, 'split': split,
                                'sentences_per_repeat': args.sample_size, 'repeats': len(group),
                                'mean_end_to_end_seconds': statistics.mean(x['end_to_end_seconds'] for x in group),
                                'min_end_to_end_seconds': min(x['end_to_end_seconds'] for x in group),
                                'max_end_to_end_seconds': max(x['end_to_end_seconds'] for x in group),
                                'mean_generation_seconds': statistics.mean(x['generation_seconds'] for x in group)})
    meta = {'gpu': torch.cuda.get_device_name(0), 'precision': 'fp32', 'batch_size': args.batch_size,
            'seed': args.seed, 'repeats': args.repeats, 'sample_size_per_split': args.sample_size,
            'sample_method': 'fixed uniform sample without replacement within each split',
            'max_input_tokens': 512, 'max_new_tokens': 128, 'num_beams': 4, 'do_sample': False,
            'length_penalty': 1.0, 'warmup_batches_per_condition': 1, 'cuda_synchronized': True,
            'timing': 'generation includes synchronized model.generate; end-to-end includes tokenization, transfer, generation, decoding and both pivot legs; excludes model loading and adapter switching',
            'torch': str(torch.__version__), 'transformers': transformers.__version__, 'peft': peft.__version__,
            'peak_cuda_allocated_bytes': torch.cuda.max_memory_allocated(),
            'input_sha256': {s: sha256(data_root / f'test_{s}.csv') for s in SPLITS},
            'adapter_sha256': {s: sha256(Path(p) / 'adapter_model.safetensors') for s, p in [('E1', args.e1_adapter), ('E2', args.e2_adapter)]},
            'code_sha256': sha256(__file__), 'order_by_repeat': [experiment_order(args.seed, i) for i in range(args.repeats)],
            'limitations': 'Sampled test items; three repeated timings in one session, not independent hardware trials. No quality claim; output length and content affect decoding cost.'}
    (output / 'benchmark_summary.json').write_text(json.dumps({'metadata': meta, 'results': summary, 'runs': records}, indent=2), encoding='utf-8')
    print('Benchmark complete.', flush=True)


if __name__ == '__main__':
    main()

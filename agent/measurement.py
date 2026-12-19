"""Paired synchronous host timing and, on CUDA, distinct device event timing."""
import time
import numpy as np


class BudgetExpired(RuntimeError):
    pass


def deadline_check(deadline):
    if time.monotonic() >= deadline:
        raise BudgetExpired('cooperative time budget exhausted')


def timed(candidate, arrays, params, backend, batch):
    backend.sync()
    if backend.name == 'cuda':
        start, end = backend.xp.cuda.Event(), backend.xp.cuda.Event()
        start.record()
    host_start = time.perf_counter_ns()
    for _ in range(batch):
        output = candidate.run(arrays, params)
    if backend.name == 'cuda':
        end.record()
        end.synchronize()
    host_ms = (time.perf_counter_ns() - host_start) / 1e6 / batch
    result = {'host_sync_ms': host_ms}
    if backend.name == 'cuda':
        result['device_event_ms'] = float(backend.xp.cuda.get_elapsed_time(start, end)) / batch
    # Keep the output alive until execution has finished.
    del output
    return result


def paired(baseline, candidate, arrays, params, backend, settings, rng, deadline):
    for _ in range(settings['warmup']):
        deadline_check(deadline)
        baseline.run(arrays, params)
        candidate.run(arrays, params)
    backend.sync()
    samples = []
    for i in range(settings['repeats']):
        deadline_check(deadline)
        order = ['baseline', 'candidate'] if rng.integers(2) else ['candidate', 'baseline']
        sample = dict(repeat=i, order=order)
        for name in order:
            deadline_check(deadline)
            fn = baseline if name == 'baseline' else candidate
            sample[name] = timed(fn, arrays, params, backend, settings['batch'])
        samples.append(sample)
    return samples


def relative_iqr(values):
    q1, median, q3 = np.percentile(values, [25, 50, 75])
    return float((q3 - q1) / median)


def summarize(case_results, backend_name, acceptance, seed):
    metric = 'device_event_ms' if backend_name == 'cuda' else 'host_sync_ms'
    ratios, details = [], []
    for case in case_results:
        a = np.array([s['baseline'][metric] for s in case['samples']])
        b = np.array([s['candidate'][metric] for s in case['samples']])
        if np.any(a <= 0) or np.any(b <= 0) or not np.isfinite(a / b).all():
            raise ValueError('invalid timing sample')
        logs = np.log(a / b)
        ratios.append(logs)
        details.append(dict(case=case['case'], baseline_median_ms=float(np.median(a)),
                            candidate_median_ms=float(np.median(b)),
                            baseline_relative_iqr=relative_iqr(a),
                            candidate_relative_iqr=relative_iqr(b),
                            paired_speedup=float(np.exp(np.median(logs))),
                            paired_time_change=float(np.exp(-np.median(logs)) - 1)))
    estimate = float(np.exp(np.mean([np.median(x) for x in ratios])))
    rng = np.random.default_rng(seed)
    bootstrap = [np.exp(np.mean([np.median(rng.choice(x, size=len(x), replace=True)) for x in ratios])) for _ in range(500)]
    low, high = [float(x) for x in np.percentile(bootstrap, [2.5, 97.5])]
    no_regression = all(d['paired_speedup'] >= 1 / (1 + acceptance['max_regression']) for d in details)
    accepted = estimate >= acceptance['min_speedup'] and low > 1 and no_regression
    return dict(metric=metric, geometric_mean_speedup=estimate, bootstrap_95_interval=[low, high],
                no_case_regression=no_regression, eligible_for_recommendation=accepted, cases=details,
                scope='Measured suite only; bootstrap interval is descriptive, not a guarantee on unseen workloads.')

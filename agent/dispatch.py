"""Resolve the callable once, outside the measured window."""


def implementation(package, operator, backend, key):
    from emkernels.registry.candidates import Candidate
    entry = package.entries[operator]
    description = entry.implementations(backend)[key]
    call = package.registry.get_operator(operator, backend, key)
    return Candidate(key, description, lambda arrays, params: call(**arrays, **params))

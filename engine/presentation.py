"""Request-local event capture. The combat engine remains authoritative."""
from contextlib import contextmanager
from contextvars import ContextVar

_sink = ContextVar('lost_shadows_presentation', default=None)

@contextmanager
def capture():
    events = []
    token = _sink.set(events)
    try:
        yield events
    finally:
        _sink.reset(token)

def emit(text, kind='info', actor='', target='', amount=None, hp=None, side=None, index=None, resource=None):
    sink = _sink.get()
    if sink is not None:
        event = dict(text=text, kind=kind, actor=actor, target=target)
        if amount is not None:
            event['amount'] = amount
        if hp is not None:
            event['hp'] = hp
        if side is not None:event['side']=side
        if index is not None:event['index']=index
        if resource is not None:event['resource']=resource
        sink.append(event)

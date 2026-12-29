"""Software-only spatial retrieval proof of concept; no neural data or implants."""
from dataclasses import dataclass

@dataclass(frozen=True)
class Memory:
    room: str
    spot: str
    cue: str
    content: str
    source: str

class MemoryPalace:
    def __init__(self):
        self._memories={}

    def save(self, memory):
        key=(memory.room.strip().lower(), memory.spot.strip().lower())
        if not all(key): raise ValueError('room and spot required')
        if not memory.source: raise ValueError('provenance source required')
        self._memories[key]=memory

    def recall(self, room, spot):
        return self._memories.get((room.strip().lower(),spot.strip().lower()))

    def search(self, query):
        q=query.casefold()
        return [m for m in self._memories.values() if q in (m.cue+' '+m.content+' '+m.room).casefold()]

    def list_rooms(self):
        return sorted({m.room for m in self._memories.values()})

def demo():
    p=MemoryPalace()
    p.save(Memory('Library','East Wall','NWB','Standardized neurophysiology file format','https://nwb.org/'))
    p.save(Memory('Library','West Wall','BIDS','Standardized neuroimaging dataset organization','https://bids.neuroimaging.io/'))
    return {'rooms':p.list_rooms(),'recall':p.recall('Library','East Wall').__dict__,
            'search': [m.__dict__ for m in p.search('neuroimaging')]}

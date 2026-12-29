import numpy as np

def codebook():
    # Overflow produces 12 signed values per byte. Sum triples to approximate a bell curve.
    v=np.arange(256,dtype=np.int64)[:,None]+1009
    return ((v**np.arange(11,23)).astype(float)/2**63).reshape(256,4,3).sum(2)

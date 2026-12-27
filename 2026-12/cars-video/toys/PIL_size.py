"""The size of a PNG, read from its first bytes, because Blender's Python has no imaging library."""
import struct
def size(path):
    with open(path, 'rb') as f: return struct.unpack('>II', f.read(24)[16:24])

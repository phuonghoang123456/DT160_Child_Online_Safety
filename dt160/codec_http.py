"""Decode archived HTTP transfers and cap expanded bodies."""
import zlib

def inflate(raw, window, limit):
    d=zlib.decompressobj(window)
    body=d.decompress(raw,limit+1)
    if len(body)>limit or d.unconsumed_tail:
        raise ValueError("Encoding output too large")
    if not d.eof or d.unused_data:
        raise ValueError("Incomplete or multiple compressed streams")
    return body

def decode(raw, codecs, limit):
    for code in reversed([s.strip().lower() for s in codecs.split(',')]):
        if code in ('','identity'):continue
        if code in ('gzip','x-gzip','deflate'):
            try:
                if code!='deflate':raw=inflate(raw,31,limit)
                else:
                    try:raw=inflate(raw,15,limit)
                    except zlib.error:raw=inflate(raw,-15,limit)
            except zlib.error as exc:raise ValueError(str(exc)) from exc
        elif code in ('br','zstd'):
            try:
                if code=='br':
                    import brotli
                    reader=brotli.Decompressor()
                    data=bytearray()
                    for start in range(0,len(raw),8192):
                        data.extend(reader.process(raw[start:start+8192]))
                        if len(data)>limit:raise ValueError("Expansion limit")
                    if not reader.is_finished():raise ValueError('Truncated br')
                    raw=bytes(data)
                else:
                    import zstandard as zstd,io
                    with zstd.ZstdDecompressor(max_window_size=81920).stream_reader(io.BytesIO(raw)) as stream:
                        raw=stream.read(limit+1)
            except ImportError as exc:raise ValueError('Install optional codec: '+str(exc)) from exc
            except Exception as exc:raise ValueError('Decode '+code+' failed: '+str(exc)) from exc
        else:raise ValueError('Unsupported content encoding '+code)
        if len(raw)>limit:raise ValueError('Expansion limit')
    return raw

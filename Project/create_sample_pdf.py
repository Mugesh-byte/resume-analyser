
import sys

def create_simple_pdf(filename):
    # This script generates a valid minimal PDF with text content.
    # Content:
    # Page 1: "John Doe PDF Resume" and "Skills: Python, Java, SQL"
    
    # We build the body pieces first to calculate lengths
    
    # Object 1: Catalog
    obj1 = b"<< /Type /Catalog /Pages 2 0 R >>"
    
    # Object 2: Pages
    obj2 = b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>"
    
    # Object 4: Font
    obj4 = b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>"
    
    # Stream content for Object 5
    stream_data = b"BT\n/F1 24 Tf\n100 700 Td\n(John Doe PDF Resume) Tj\n0 -50 Td\n(Skills: Python, Java, SQL) Tj\nET"
    stream_len = len(stream_data)
    
    # Object 5: Stream Wrapper
    obj5_start = f"<< /Length {stream_len} >>\nstream\n".encode('latin1')
    obj5_end = b"\nendstream"
    
    # Object 3: Page (references obj 4 and 5)
    obj3 = b"<< /Type /Page /Parent 2 0 R /Resources << /Font << /F1 4 0 R >> >> /MediaBox [0 0 612 792] /Contents 5 0 R >>"

    # Now assemble the file and track offsets
    f = open(filename, 'wb')
    
    offsets = []
    
    def write_line(data):
        current_pos = f.tell()
        f.write(data)
        f.write(b'\n')
        return current_pos

    # Header
    write_line(b"%PDF-1.1")
    
    # Obj 1
    offsets.append(f.tell())
    write_line(b"1 0 obj")
    write_line(obj1)
    write_line(b"endobj")
    
    # Obj 2
    offsets.append(f.tell())
    write_line(b"2 0 obj")
    write_line(obj2)
    write_line(b"endobj")
    
    # Obj 3
    offsets.append(f.tell())
    write_line(b"3 0 obj")
    write_line(obj3)
    write_line(b"endobj")
    
    # Obj 4
    offsets.append(f.tell())
    write_line(b"4 0 obj")
    write_line(obj4)
    write_line(b"endobj")
    
    # Obj 5
    offsets.append(f.tell())
    write_line(b"5 0 obj")
    f.write(obj5_start)
    f.write(stream_data)
    f.write(obj5_end)
    f.write(b'\n')
    write_line(b"endobj")
    
    # Xref
    xref_pos = f.tell()
    write_line(b"xref")
    write_line(f"0 {len(offsets) + 1}".encode('latin1'))
    write_line(b"0000000000 65535 f ")
    for off in offsets:
        write_line(f"{off:010} 00000 n ".encode('latin1'))
        
    # Trailer
    write_line(b"trailer")
    write_line(f"<< /Size {len(offsets) + 1} /Root 1 0 R >>".encode('latin1'))
    write_line(b"startxref")
    write_line(f"{xref_pos}".encode('latin1'))
    write_line(b"%%EOF")
    
    f.close()
    print(f"Created {filename}")

if __name__ == "__main__":
    create_simple_pdf("resumes/sample_resume.pdf")

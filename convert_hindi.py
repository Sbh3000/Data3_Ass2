import sys

def convert_to_tab():
    """
    Reads CoNLL/SSF style file and tries to output: Word, POS, Head, Label
    """
    for line in sys.stdin:
        line = line.strip()
        if not line:
            print()
            continue
        
        parts = line.split()
        # Heuristic: If line has many columns, assume it's data
        if len(parts) >= 4:
            try:
                # Adjust indices based on your specific CoNLL format
                # Usually: Word=1, POS=4, Head=6, Label=7
                word = parts[1]
                pos = parts[4] 
                head = parts[6]
                label = parts[7]
                print(f"{word}\t{pos}\t{head}\t{label}")
            except IndexError:
                pass

if __name__ == "__main__":
    convert_to_tab()
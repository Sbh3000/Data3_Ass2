import sys

# Transition Constants
SH = 0; RE = 1; RA = 2; LA = 3;

# Dependency Labels (extended list to cover standard treebanks)
labels = ["nsubj", "csubj", "nsubjpass", "csubjpass", "dobj", "iobj", "ccomp", "xcomp", "nmod", "advcl", "advmod", "neg", "aux", "auxpass", "cop", "mark", "discourse", "vocative", "expl", "nummod", "acl", "amod", "appos", "det", "case", "compound", "mwe", "goeswith", "name", "foreign", "conj", "cc", "punct", "list", "parataxis", "remnant", "dislocated", "reparandum", "root", "dep", "nmod:npmod", "nmod:tmod", "nmod:poss", "acl:relcl", "cc:preconj", "compound:prt"]

def read_sentences():
    sentence = []
    sentences = []
    for line in sys.stdin:
        line = line.strip()
        if not line:
            if len(sentence) > 0:
                sentences.append(sentence)
                sentence = []
        elif line[0] != "#":
            token = line.split("\t")
            # Ensure we have at least 4 columns (Word, POS, Head, Label)
            if len(token) >= 4:
                sentence.append(token)
    if len(sentence) > 0:
        sentences.append(sentence)
    return sentences

def attach_orphans(arcs, n):
    attached = []
    for (h, d, l) in arcs:
        attached.append(d)
    for i in range(1, n):
        if not i in attached:
            arcs.append((0, i, "root"))

def print_tab(arcs, words, tags):
    # Reconstruct dictionary of heads and labels for printing
    hs = {i: 0 for i in range(len(words))}
    ls = {i: "_" for i in range(len(words))}
    
    for (h, d, l) in arcs:
        hs[d] = h
        ls[d] = l
        
    for i in range(1, len(words)):
        # Output format: Word <tab> POS <tab> Head <tab> Label
        print("\t".join([words[i], tags[i], str(hs[i]), ls[i]]))
    print()

def print_tree(root, arcs, words, indent):
    if root == 0:
        print(" ".join(words[1:]))
    children = [(root, i, l) for i in range(len(words)) for l in labels if (root, i, l) in arcs]
    # Fallback to capture labels not in our explicit list
    known_children = [c[1] for c in children]
    others = [(root, i, l) for (h,i,l) in arcs if h == root and i not in known_children]
    children.extend(others)

    for (h, d, l) in sorted(children):
        print(indent + l + "(" + words[h] + "_" + str(h) + ", " + words[d] + "_" + str(d) + ")")
        print_tree(d, arcs, words, indent + "  ")

def transition(trans, stack, buffer, arcs):
    action = trans[0]
    label = trans[1]

    # SHIFT
    if action == SH:
        if buffer:
            stack.insert(0, buffer.pop(0))
    
    # LEFT-ARC
    elif action == LA:
        if stack and buffer:
            arcs.append((buffer[0], stack.pop(0), label))
            
    # RIGHT-ARC
    elif action == RA:
        if stack and buffer:
            arcs.append((stack[0], buffer[0], label))
            stack.insert(0, buffer.pop(0))
            
    # REDUCE
    elif action == RE:
        if stack:
            stack.pop(0)

    return stack, buffer, arcs

def oracle(stack, buffer, gold_heads, gold_labels, gold_children, current_arcs):
    """
    Standard Arc-Eager Static Oracle Logic (Goldberg & Nivre, 2012)
    """
    if not stack or not buffer:
        return (SH, "_")

    top = stack[0]        # Stack Top
    next_token = buffer[0] # Buffer Front

    # 1. LEFT-ARC Condition
    # If the correct head of 'Top' is 'Next', we must attach immediately.
    # Constraint: Root (0) cannot be a dependent.
    if gold_heads[top] == next_token and top != 0:
        return (LA, gold_labels[top])

    # 2. RIGHT-ARC Condition
    # If the correct head of 'Next' is 'Top', attach now.
    if gold_heads[next_token] == top:
        return (RA, gold_labels[next_token])

    # 3. REDUCE Condition
    # We reduce if 'Top' is done. 
    # 'Top' is done if:
    #   a) It has already found its head (has_head is True)
    #   b) It has NO children waiting in the buffer.
    
    # Check if Top has a head in current arcs
    has_head = False
    for (h, d, l) in current_arcs:
        if d == top:
            has_head = True
            break
            
    if has_head:
        # Check if any of Top's GOLD children are still in the buffer
        children_in_buffer = False
        if top in gold_children:
            for child in gold_children[top]:
                if child in buffer:
                    children_in_buffer = True
                    break
        
        # If no children are waiting in buffer, we can safely Reduce
        if not children_in_buffer:
            return (RE, "_")

    # 4. DEFAULT: Shift
    return (SH, "_")

def parse(sentence):
    # Prepare Data Structures
    # Our indices: 0=Root, 1=First Word
    words = ["root"] + [sentence[i][0] for i in range(len(sentence))]
    tags = ["_"] + [sentence[i][1] for i in range(len(sentence))]
    
    # Gold standard maps (Index -> Head/Label)
    gold_heads = [0] * len(words)
    gold_labels = ["_"] * len(words)
    gold_children = {} # Map Head -> List of Children indices

    for i in range(len(sentence)):
        idx = i + 1 
        h = int(sentence[i][2])
        l = sentence[i][3]
        gold_heads[idx] = h
        gold_labels[idx] = l
        
        if h not in gold_children:
            gold_children[h] = []
        gold_children[h].append(idx)

    # Parser State Initialization
    stack = [0]
    buffer = [x for x in range(1, len(words))]
    arcs = []
    
    # Parse Loop
    while buffer:
        trans = oracle(stack, buffer, gold_heads, gold_labels, gold_children, arcs)
        stack, buffer, arcs = transition(trans, stack, buffer, arcs)
        
    attach_orphans(arcs, len(words))
    
    if tab_format:
        print_tab(arcs, words, tags)
    else:
        print_tree(0, arcs, words, "")

if __name__ == "__main__":
    tab_format = False
    if len(sys.argv) == 2 and sys.argv[1] == "tab":
        tab_format = True
        
    for sentence in read_sentences():
        parse(sentence)
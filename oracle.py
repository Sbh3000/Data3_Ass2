import sys

# Transition Constants
SH = 0; RE = 1; RA = 2; LA = 3;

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
    hs = {i: 0 for i in range(len(words))}
    ls = {i: "_" for i in range(len(words))}
    
    for (h, d, l) in arcs:
        hs[d] = h
        ls[d] = l
        
    for i in range(1, len(words)):
        print("\t".join([words[i], tags[i], str(hs[i]), ls[i]]))
    print()

def print_tree(root, arcs, words, indent):
    if root == 0:
        print(" ".join(words[1:]))
        
    # UPDATED: Dynamic label handling for Hindi support
    children = [(h, d, l) for (h, d, l) in arcs if h == root]
    
    for (h, d, l) in sorted(children, key=lambda x: x[1]): # Sort by dependent index
        print(indent + l + "(" + words[h] + "_" + str(h) + ", " + words[d] + "_" + str(d) + ")")
        print_tree(d, arcs, words, indent + "  ")

def transition(trans, stack, buffer, arcs):
    action = trans[0]
    label = trans[1]

    if action == SH:
        if buffer:
            stack.insert(0, buffer.pop(0))
    elif action == LA:
        if stack and buffer and stack[0] != 0:
            arcs.append((buffer[0], stack.pop(0), label))
    elif action == RA:
        if stack and buffer:
            arcs.append((stack[0], buffer[0], label))
            stack.insert(0, buffer.pop(0))
    elif action == RE:
        if stack:
            stack.pop(0)

    return stack, buffer, arcs

def oracle(stack, buffer, gold_heads, gold_labels, gold_children, current_arcs):
    if not stack or not buffer:
        return (SH, "_")

    top = stack[0]
    next_token = buffer[0]

    # 1. LEFT-ARC
    if gold_heads[top] == next_token and top != 0:
        return (LA, gold_labels[top])

    # 2. RIGHT-ARC
    if gold_heads[next_token] == top:
        return (RA, gold_labels[next_token])

    # 3. REDUCE
    has_head = False
    for (h, d, l) in current_arcs:
        if d == top:
            has_head = True
            break
            
    if has_head:
        children_in_buffer = False
        if top in gold_children:
            for child in gold_children[top]:
                if child in buffer:
                    children_in_buffer = True
                    break
        
        if not children_in_buffer:
            return (RE, "_")

    # 4. SHIFT
    return (SH, "_")

def parse(sentence):
    words = ["root"] + [sentence[i][0] for i in range(len(sentence))]
    tags = ["_"] + [sentence[i][1] for i in range(len(sentence))]
    
    gold_heads = [0] * len(words)
    gold_labels = ["_"] * len(words)
    gold_children = {}

    for i in range(len(sentence)):
        idx = i + 1 
        h = int(sentence[i][2])
        l = sentence[i][3]
        gold_heads[idx] = h
        gold_labels[idx] = l
        
        if h not in gold_children:
            gold_children[h] = []
        gold_children[h].append(idx)

    stack = [0]
    buffer = [x for x in range(1, len(words))]
    arcs = []
    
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
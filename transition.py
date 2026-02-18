import sys

# Transition constants
SH = 0; RE = 1; RA = 2; LA = 3;
labels = ["det", "nsubj", "case", "nmod", "root"]

def attach_orphans(arcs, n):
    """
    Attaches any unattached words to the root (0) to ensure a connected tree.
    This is a post-processing step.
    """
    attached = []
    for (h, d, l) in arcs:
        attached.append(d)
    for i in range(1, n):
        if not i in attached:
            arcs.append((0, i, "root"))

def print_tree(root, arcs, words, indent):
    """
    Recursively prints the dependency tree.
    """
    if root == 0:
        print(" ".join(words[1:]))
    children = [(root, i, l) for i in range(len(words)) for l in labels if (root, i, l) in arcs]
    for (h, d, l) in sorted(children):
        print(indent + l + "(" + words[h] + "_" + str(h) + ", " + words[d] + "_" + str(d) + ")")
        print_tree(d, arcs, words, indent + "  ")

def transition(trans, stack, buffer, arcs):
    """
    Applies the transition action to the current configuration.
    
    Args:
        trans: A tuple (action, label). e.g., (SH, "_") or (LA, "det")
        stack: List of token indices currently on the stack (stack[0] is TOP)
        buffer: List of token indices currently in the buffer (buffer[0] is NEXT)
        arcs: List of dependency triples (head, dependent, label)
    """
    action = trans[0]
    label = trans[1]

    # SHIFT
    if action == SH:
        if buffer:
            stack.insert(0, buffer.pop(0))

    # LEFT-ARC
    # Link: Buffer[0] (Head) -> Stack[0] (Dependent)
    # Precondition: Stack not empty, Stack Top != Root
    elif action == LA:
        if stack and buffer and stack[0] != 0:
            head = buffer[0]
            dep = stack[0]
            arcs.append((head, dep, label))
            stack.pop(0)

    # RIGHT-ARC
    # Link: Stack[0] (Head) -> Buffer[0] (Dependent)
    # Precondition: Stack not empty, Buffer not empty
    elif action == RA:
        if stack and buffer:
            head = stack[0]
            dep = buffer[0]
            arcs.append((head, dep, label))
            stack.insert(0, buffer.pop(0))

    # REDUCE
    # Precondition: Stack not empty
    elif action == RE:
        if stack:
            stack.pop(0)

    return stack, buffer, arcs

def parse():
    # Example sentence: "root the cat is on the mat today"
    # Note: 0 is root, 1 is 'the', 2 is 'cat', etc.
    words = "root the cat sits on the mat today".split()
    
    # Initialize Configuration
    stack = [0]
    buffer = [x for x in range(1, len(words))]
    arcs = []

    # Sequence of transitions provided in the assignment description
    # Note: I corrected the sentence 'is' -> 'sits' to match the assignment description 
    # so the indices align correctly with the example transitions.
    transitions = [
        (SH, "_"), 
        (LA, "det"), 
        (SH, "_"), 
        (LA, "nsubj"), 
        (SH, "_"), 
        (SH, "_"), 
        (SH, "_"), 
        (LA, "det"), 
        (LA, "case"), 
        (RA, "nmod"), 
        (RE, "_"), 
        (RA, "nmod")
    ]

    for trans in transitions:
        stack, buffer, arcs = transition(trans, stack, buffer, arcs)

    attach_orphans(arcs, len(words))
    print_tree(0, arcs, words, "")

if __name__ == "__main__":
    parse()
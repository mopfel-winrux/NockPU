from noun import * # make this a pip package some day
import sys

def cue_noun(data):
    x = cue(int.from_bytes(data[5:], 'little'))

    hed_len = (x.head.bit_length()+7)//8
    mark = x.head.to_bytes(hed_len,'little').decode()
    noun = x.tail
    return (mark,noun)


memory = [0]
bitmask = (1 << 28) - 1
NIL = bitmask
EXECUTE_BIT = 1 << 63
HED_TAG_BIT = 1 << 57
TEL_TAG_BIT = 1 << 56
LARGE_ATOM_BIT = 1 << 60

def emit_large_atom(value):
    limbs = []
    while value > 0:
        limbs.append(value & bitmask)
        value >>= 28
    if not limbs:
        limbs = [0]

    header_addr = len(memory)
    memory.append(0)

    limb_addrs = []
    for _ in limbs:
        limb_addrs.append(len(memory))
        memory.append(0)

    for i, limb in enumerate(limbs):
        is_last = i == (len(limbs) - 1)
        tel_tag = TEL_TAG_BIT if is_last else 0
        tel_val = NIL if is_last else limb_addrs[i + 1]
        memory[limb_addrs[i]] = (
            HED_TAG_BIT
            | tel_tag
            | ((limb & bitmask) << 28)
            | (tel_val & bitmask)
        )

    memory[header_addr] = (
        LARGE_ATOM_BIT
        | TEL_TAG_BIT
        | ((limb_addrs[0] & bitmask) << 28)
        | (len(limbs) & bitmask)
    )
    return header_addr

def emit_noun(noun):
    if isinstance(noun, Cell):
        return 0, emit_cell(noun)
    if isinstance(noun, int):
        if noun <= bitmask:
            return 1, noun & bitmask
        return 0, emit_large_atom(noun)
    raise TypeError("unsupported noun type")

def emit_cell(noun):
    cell_loc = len(memory)
    if len(memory) == 1:
        memory.append(EXECUTE_BIT)
    else:
        memory.append(0)

    hed_tag, hed_val = emit_noun(noun.head)
    tel_tag, tel_val = emit_noun(noun.tail)
    memory[cell_loc] |= (
        (hed_tag << 57)
        | (tel_tag << 56)
        | ((hed_val & bitmask) << 28)
        | (tel_val & bitmask)
    )
    return cell_loc

def inorder_traversal(noun):
    if isinstance(noun, int):
        print("error")
        return
    emit_cell(noun)

number = "59.500.485.596.334.891.570.437"

def main():
    # Check if two arguments (excluding the script name) are provided
    if len(sys.argv) != 3:
        print("Usage: python3 noun_converter.py <jammed-noun> <filename>")
        sys.exit(1)

    # Extract arguments
    number_str = sys.argv[1]
    filename = sys.argv[2]
    noun = None
    # Validate if the first argument is a number
    try:
        # Attempt to convert the number argument to a float
        number = int(number_str.replace('.',''))
        noun = cue(number)
        #pretty(noun, False)
        #print(noun)
    except ValueError:
        print("The first argument must be a number.")
        sys.exit(1)

    inorder_traversal(noun)
    memory[0] = len(memory)
    #for mem in memory:
    #    print(format(mem, '016x'))

    # Work with the file
    try:
        with open(filename, 'w') as file:
            for mem in memory:
                file.write(format(mem, '016x')+'\n')
    except IOError as e:
        print(f"An error occurred while working with the file: {e}")
        sys.exit(1)
    
if __name__ == "__main__":
    main()

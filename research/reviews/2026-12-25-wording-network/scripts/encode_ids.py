"""Turn the arrays of a page into the id sequences that the network reads."""
import numpy as np

# Id layout of the word channel.
SPECIAL = {"pad": 0, "code": 1, "num": 2, "pict": 3, "sym": 4}
BOUNDARY = {"paragraph": 5, "heading": 6, "list-item": 7, "table-cell": 8, "gap": 9, "sentence": 10}
N_TAGS = 48          # Penn tags of the engine, 0 for an unknown tag.
OOV_BASE = 11        # 11 .. 11+N_TAGS-1: a word outside the list, by its tag.
N_SPECIAL = OOV_BASE + N_TAGS
TAG_BOUNDARY = N_TAGS  # tag channel id of a boundary token; N_TAGS+1 ids in all.
CODE, NUM, PICT, UNSEEN = -1, -2, -3, -4
DASH_TAG = False         # Set for the input of the product.


def sequence(arrays, vocabulary, ranked_index=None, neutral=True, structure=True, drop_cells=False, max_tokens=4000):
    """Return word, tag, cap ids and, per position, the sentence it belongs to (-1 for a boundary)."""
    tok, pos, cap, mark = arrays["tok"], arrays["pos"], arrays["cap"], arrays["mark"]
    sent, blk, kinds, gaps = arrays["sent"], arrays["blk"], arrays["b_kind"], arrays["b_gap"]
    comma, arrow = ranked_index.get(",", -1), ranked_index.get("->", -1)
    words, tags, caps, owner = [], [], [], []
    last_block, last_sentence = -1, -1
    for i in range(len(tok)):
        b = int(blk[i])
        if drop_cells and kinds[b] == 3:
            continue
        code, m = int(tok[i]), int(mark[i])
        if neutral and m == 3:
            continue  # A pictograph is one of the marks that the first reading counts.
        if b != last_block:
            if structure:
                if gaps[b]:
                    words.append(BOUNDARY["gap"]); tags.append(TAG_BOUNDARY); caps.append(0); owner.append(-1)
                words.append(5 + int(kinds[b])); tags.append(TAG_BOUNDARY); caps.append(0); owner.append(-1)
            else:
                words.append(BOUNDARY["sentence"]); tags.append(TAG_BOUNDARY); caps.append(0); owner.append(-1)
            last_block, last_sentence = b, int(sent[i])
        elif int(sent[i]) != last_sentence:
            words.append(BOUNDARY["sentence"]); tags.append(TAG_BOUNDARY); caps.append(0); owner.append(-1)
            last_sentence = int(sent[i])
        if neutral and m == 1 and code != CODE:
            code = comma if comma >= 0 else UNSEEN
        elif neutral and m == 2 and code != CODE:
            code = arrow if arrow >= 0 else UNSEEN
        if code == CODE:
            wid = SPECIAL["code"]
        elif code == NUM:
            wid = SPECIAL["num"]
        elif code == PICT:
            wid = SPECIAL["pict"]
        elif 0 <= code < vocabulary:
            wid = N_SPECIAL + code
        else:
            wid = OOV_BASE + int(pos[i])
        # The network was fitted with the own tag of an em dash. The product and the
        # measurement give it the tag of a comma, so that the dash cannot be told.
        dash = neutral and m == 1 and code != CODE and DASH_TAG
        words.append(wid); tags.append(7 if dash else int(pos[i])); caps.append(int(cap[i])); owner.append(int(sent[i]))
        if len(words) >= max_tokens:
            break
    return (np.asarray(words, np.int64), np.asarray(tags, np.int64), np.asarray(caps, np.int64), np.asarray(owner, np.int64))

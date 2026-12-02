"""film_vo.py for scripts/vo_fit.py: a complete config for a 45 s Mark-style voice-over film (a fictional store-analytics
product, "Atlas", launching an AI connector). It has the structure of a real, finished film: hook, old way, reveal on the
product name, three pillars, features, "Now just ask", a montage list, callback, claim, end card.
Copy this next to your film, then change PHRASES, DROP, MUSIC, EVENTS, scenes() and keys(). Everything is in FILM seconds.

    WHISPER_PY=<python with whisper> python $S/vo_fit.py film_vo.py --report vo/candidates/*.wav
    WHISPER_PY=... python $S/vo_fit.py film_vo.py vo/candidates/<pick>.wav --tag v1
"""

# The script exactly as sent to the TTS engine, split into lines (key, sentence). Keys name the lines for EVENTS and scenes().
PHRASES = [('hook', "You ask your AI about your store, and it can't see a thing."),
           ('old', 'So you export, download, upload, and repeat, every single week.'),
           ('intro', 'Introducing Atlas MCP, so your AI can finally see your store.'),
           ('sys', 'One link, eight tools, read-only.'),
           ('feat', 'Paste the link into Claude, ChatGPT or Grok, and eight tools read your orders, your products and your revenue, '
                    'but never customer emails, addresses, notes or payment details.'),
           ('ask', 'Now just ask:'),
           ('list', "which products sold best last week, which ads are still converting, how concentrated your revenue is, who's "
                    'slowing down, and which invoices are still due.'),
           ('call', "This time, your AI answers, straight from your store's own numbers."),
           ('claim', 'Your store. Your AI.'),
           ('end', 'Atlas MCP.')]

# Whisper's usual mishearings of THIS script (normalised: lowercase, no punctuation) -> the script word. Digits map to words already.
ALIAS = {'clod': 'claude', 'clog': 'claude', 'clawed': 'claude', 'cloud': 'claude', 'grog': 'grok', 'do': 'due', 'gbt': 'gpt'}
JOIN = [('read', 'only')]     # heard pairs to join even though the first is itself a script word

LEAD = .45                    # the take's first sound lands here on the film
DROP = ('intro', 'atlas', -.03)   # the click RELEASES 30 ms before the product name: the music's bar line goes here

# The music take (paths relative to this file). bar1 = its first downbeat in the full groove, root = strongest bass note (Hz).
MUSIC = dict(take='gen/house_2.wav', stems='stems/house_2', bpm=120, bar1=1.150, root=123.47, vo_db=-9,
             style=dict(pre_silence=.25, claim_drums_db=-14))   # extra score.py style keys

# Music events fitted into the breath between two lines. need: 4 = on a bar line, 2 = half a bar, 1 = any beat.
# The window runs from OFF(after) + lo (default -0.1) to ON(before) + hi (default -0.02), or to a word of `before` + hi.
EVENTS = {'mid': dict(after='feat', before='ask', need=4),                                  # the re-drop on "Now just ask"
          'brk': dict(after='call', before='claim', need=1),                                # the claim card
          'end': dict(after='claim', before='end', need=4, lo=-.05, hi_word='atlas', hi=-.12)}   # the end card
END_EVENT = 'end'             # the film ends max(3.2 s after it, 2.4 s after the last word decays): TAIL = (3.2, 2.4)


def scenes(W, ON, OFF, T):
    """scene name -> start. W(line, word, n=1) = a word's onset; ON/OFF(line) = where its sound starts/decays;
    T = {DROP, BEAT, DUR, <each event>}. Start a scene ~0.3 s before its line; a scene opening with a dive ~0.6 s."""
    return {'h1': 0., 'h2': W('old', 'export') - .35,
            'h3': max(W('old', 'week') + .05, T['DROP'] - 1.25),   # the pile squeezes into the bar on "week"
            'h4': T['DROP'], 'h5': W('sys', 'one') - .22,           # the first cube is already falling on frame 1
            'h6': W('feat', 'paste') - .6, 'h7': W('feat', 'and') - .3, 'h8': W('feat', 'but') - .3,
            'h9': T['mid'], 'h10': W('list', 'which') - .3, 'h11': W('call', 'this') - .3, 'h12': T['brk'], 'h13': T['end']}


def keys(W, ON, OFF, T):
    """the spoken words the picture lands things on (objects start moving ~0.2 s before these)"""
    return dict(T_INTRO=W('intro', 'introducing'), refuse=W('hook', 'and'),
                words=[W('old', k) for k in ('export', 'download', 'upload', 'repeat')], every=W('old', 'every'), week=W('old', 'week'),
                so=W('intro', 'so'), cubes=[W('sys', k) for k in ('one', 'eight', 'readonly')],
                apps=[W('feat', k) for k in ('claude', 'chatgpt', 'grok')], counters=[W('feat', k) for k in ('orders', 'products', 'revenue')],
                strikes=[W('feat', k) for k in ('emails', 'addresses', 'notes', 'payment')],
                questions=[W('list', 'which'), W('list', 'which', 2), W('list', 'how'), W('list', 'whos'), W('list', 'which', 3)],
                name=W('intro', 'atlas'), end_name=W('end', 'atlas'), claim=W('claim', 'your'))

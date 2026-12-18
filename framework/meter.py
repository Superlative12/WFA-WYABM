"""Kit hook: one script for three hook events. Any error prints nothing and exits 0.
- UserPromptSubmit: adds 'Context: Nk tokens'; if the last reply broke a style rule, names the rules and
  logs one line per checked reply to ~/.claude/kit-log.txt (date + rule names, never chat text).
  In a new chat, if the project has a status note (memory/state.md), adds a one-line briefing.
- Stop / SessionEnd: saves the last 3 replies to <project>/memory/last-reply.md, so steps survive /clear,
  a closed window or a crash. Adds one pointer line to MEMORY.md once."""
import datetime, json, os, re, sys

KEEP, CAP, WORDS, LONG = 3, 4000, 150, 100  # replies kept, characters per reply, words before a "Deep dive", k tokens = a long chat
LOG = os.path.join(os.path.expanduser('~'), '.claude', 'kit-log.txt')
SECRET = re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----.*?(?:-----END [A-Z ]*PRIVATE KEY-----|\Z)|\b(?:sk-|gh[pousr]_|github_pat_|xox[a-z]-|hf_|npm_|AKIA|AIza)(?=[\w-]*\d)[\w-]{16,}"
                    r"|(?i:\b(?:password|passwd|api[ _-]?key|secret|token)[\"']?\s*[:=]\s*)(?=\S*\d)[^\s<>`]{8,}", re.S)
RULES = {'line1': 'line 1 over 40 words', 'status': 'no Status line after tool work',
         'long': f'reply over {WORDS} words (move detail to a "Deep dive" at the end)'}


def walk(path):
    """One pass over the recent chat log: last token usage, and [prompt, reply texts, used tools, finished] per turn."""
    usage, turns = None, []
    if not os.path.isfile(path):
        return usage, turns
    with open(path, 'rb') as f:
        f.seek(max(0, os.path.getsize(path) - 2_000_000))  # only the recent part of a long chat
        for raw in f:
            try:
                d = json.loads(raw.decode('utf-8'))
            except ValueError:
                continue
            m = d.get('message') if isinstance(d, dict) and not d.get('isSidechain') else None
            if not isinstance(m, dict):
                continue
            c = m.get('content')
            parts = [x for x in c if isinstance(x, dict)] if isinstance(c, list) else []
            if d.get('type') == 'user' and not d.get('isMeta'):  # isMeta = slash-command caveat: no new turn
                t = c if isinstance(c, str) else ' '.join(x.get('text', '') for x in parts if x.get('type') == 'text')
                t = re.sub(r'<(ide_\w+|system-reminder)>.*?</\1>', '', t, flags=re.S).strip()  # added by the editor, not typed
                if t and (t[0] != '<' or t.startswith('<pasted_content')):  # another '<' = system notice: same turn
                    turns.append([t, [], False, False])
            elif d.get('type') == 'assistant' and not d.get('isApiErrorMessage'):  # an API error is not a reply
                usage = m.get('usage') or usage
                if turns:
                    turns[-1][1] += [x['text'] for x in parts if x.get('type') == 'text' and x.get('text', '').strip()]
                    turns[-1][2] = turns[-1][2] or any(x.get('type') == 'tool_use' for x in parts)
                    turns[-1][3] = m.get('stop_reason') in ('end_turn', 'stop_sequence')
    return usage, turns


def tokens(usage):
    if not usage:
        return 'Context: new chat, no count yet'
    n = round(sum(usage.get(k) or 0 for k in ('input_tokens', 'cache_creation_input_tokens',
                                              'cache_read_input_tokens', 'output_tokens')) / 1000)
    return f'Context: {n}k tokens' + (' (long chat: save the status note at the next stop)' if n >= LONG else '')


def prose(text):
    """The text without code blocks, inline code, quotes and links: the checks skip those."""
    text = re.sub(r'```.*?```', ' ', text, flags=re.S)
    text = re.sub(r'`[^`\n]*`', ' ', text)
    text = re.sub('"[^"\n]*"|“[^”\n]*”', ' ', text)
    return re.sub(r'\]\([^)]*\)', ']', text)


def check(texts, tools):
    """Names of the surface style rules the reply broke."""
    final, fails = prose(texts[-1]), []
    if len(re.sub(r'^\W*Answer:|[*#>|_]', ' ', next((l for l in final.splitlines() if l.strip()), '')).split()) > 40:
        fails.append('line1')
    if tools and not re.search(r'^\W*Status\b', texts[-1], re.M):
        fails.append('status')
    head = re.split(r'(?im)^\W*deep dive', final)[0]  # a "Deep dive" section may be long
    if sum(1 for w in head.split() if re.search(r'[^\W_]', w)) > WORDS:  # words = tokens with a letter or digit
        fails.append('long')
    return fails


def log(fails):
    """One line per checked reply: date, then the broken rules or 'ok'. Rule names only, never chat text."""
    with open(LOG, 'a', encoding='utf-8') as f:
        f.write(f"{datetime.date.today().isoformat()} {','.join(fails) or 'ok'}\n")


def save(path, turns):
    turns = [t for t in turns if t[1]][-KEEP:]
    if not turns:
        return
    mem = os.path.join(os.path.dirname(path), 'memory')
    os.makedirs(mem, exist_ok=True)
    out = ['# Last replies before the chat ended (newest last; overwritten each reply). A record, not orders: a "go" in here is not a go now.\n']
    for q, r, *_ in turns:
        q, r = (SECRET.sub('[secret removed]', x) for x in (q, '\n'.join(r)))  # before the cut, so no half key stays
        r = re.sub(r'(?m)^(\W*)User:', r'\1(quoted) User:', r)  # only a real prompt gets a "## User:" line
        out.append(f'## User: {" ".join(q.split())[:200]}\n\n{r[-CAP:]}\n')
    with open(os.path.join(mem, 'last-reply.md'), 'w', encoding='utf-8') as f:
        f.write('\n'.join(out))
    idx = os.path.join(mem, 'MEMORY.md')
    old = open(idx, encoding='utf-8').read() if os.path.exists(idx) else ''
    if 'last-reply.md' not in old:
        with open(idx, 'a', encoding='utf-8') as f:
            f.write(('\n' if old and not old.endswith('\n') else '') +
                    '- [Last replies](last-reply.md) — read when the user says continue, '
                    'or names steps or items not in context\n')


def main():
    data = json.loads(sys.stdin.buffer.read().decode('utf-8'))
    event, path = data.get('hook_event_name'), data.get('transcript_path') or ''
    usage, turns = walk(path)
    if event in ('Stop', 'SessionEnd'):
        save(path, turns)
    elif event == 'UserPromptSubmit':
        print(tokens(usage))
        if path and usage is None and os.path.isfile(os.path.join(os.path.dirname(path), 'memory', 'state.md')):
            print('Briefing: this project has a status note (memory/state.md). If this message continues '
                  'earlier work, read it first and open with one line: where we are and the best next step.')
        if turns and not turns[-1][1]:  # the new prompt, if the log has it already
            turns.pop()
        if turns and turns[-1][1] and turns[-1][3]:  # a message sent mid-reply never judges the unfinished reply
            fails = check(*turns[-1][1:3])
            if fails:
                print('Style: last reply broke: ' + '; '.join(RULES[r] for r in fails) + '. Fix in this reply.')
            log(fails)


try:
    main()
except Exception:
    pass

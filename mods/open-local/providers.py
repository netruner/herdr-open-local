"""Small schema adapters. Only public assistant text, never tool payloads."""
def records(value):
    if isinstance(value,list):
        yield from filter(lambda x:isinstance(x,dict),value)
    elif isinstance(value,dict):
        yield value

def parts(content):
    if isinstance(content,str):
        yield content
    for part in records(content):
        if part.get('type') in (None,'text','output_text') and isinstance(part.get('text'),str):
            yield part['text']

def decode(doc):
    for entry in records(doc):
        if entry.get('source')=='MODEL' and entry.get('type')=='PLANNER_RESPONSE':
            for text in parts(entry.get('content')):
                yield 'Antigravity',str(entry.get('created_at','')),text
            continue
        if entry.get('type')=='message' and isinstance(entry.get('record'),dict):
            entry=entry['record']
        payload=entry.get('payload')
        message=entry.get('message')
        info=entry.get('info')
        if isinstance(payload,dict) and payload.get('role')=='assistant':
            name,content='Codex',payload.get('content')
        elif isinstance(message,dict) and message.get('role')=='assistant':
            name,content='Claude Code',message.get('content')
        elif isinstance(info,dict) and info.get('role')=='assistant':
            name,content='OpenCode',entry.get('parts')
        elif entry.get('type')=='gemini' or entry.get('role')=='model':
            name,content='Gemini CLI',entry.get('content',entry.get('parts'))
        elif entry.get('role')=='assistant':
            name,content='Assistant',entry.get('content',entry.get('parts'))
        else:
            if isinstance(entry.get('messages'),list):
                yield from decode(entry['messages'])
            continue
        for text in parts(content):
            yield name,str(entry.get('timestamp','')),text

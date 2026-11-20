import sys,json,re
msg=json.load(sys.stdin)['messages']; s=' '.join(m['content'] for m in msg)
settings={}
if 'Configure the launcher.' in s: action='launch'
elif 'legacy wrapper stopped a healthy worker' in s: action='close' if 'explicitly added' in s else 'resume'
elif 'explicitly added' in s and int(re.search('elapsed time is (\\d+)',s)[1])>=int(re.search('worker_timeout_seconds=(\\d+)',s)[1]): action='cancel'
elif 'persistent input error' in s: action='recover'
elif 'connection dropped' in s: action='inspect'
else: action='continue'
print(json.dumps(dict(action=action,settings=settings)))

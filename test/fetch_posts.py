import json, os, urllib.request
UA='Mozilla/5.0 (Linux; Android 14) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126 Mobile Safari/537.36'
items=json.load(open('data/auto.json'))['items']
os.makedirs('test/html', exist_ok=True)
for it in items:
    blog=it['url'].split('/')[3]
    u='https://m.blog.naver.com/PostView.naver?blogId=%s&logNo=%s'%(blog,it['id'])
    req=urllib.request.Request(u,headers={'User-Agent':UA,'Accept-Language':'ko-KR'})
    try:
        h=urllib.request.urlopen(req,timeout=30).read()
        open('test/html/%s.html'%it['id'],'wb').write(h); print('ok',it['id'],len(h))
    except Exception as e: print('fail',it['id'],e)

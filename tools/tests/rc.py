import random,json
for seed in(11,12,13,14):
    g=page(1360,860); random.seed(seed); log=[]
    for i in range(150):
        c=g.locator('button:visible:enabled:not(#zip):not(.get)'); bt=c.nth(random.randrange(c.count())); log.append(bt.get_attribute("id")); bt.click(timeout=3000,force=True)
        if i%10==0: g.wait_for_timeout(200)
    g.wait_for_timeout(3000); h=g.evaluate("""async()=>{const D=await(await fetch('data.json')).json(),S=JSON.parse(localStorage.getItem('apple-tree-2'));if(!S.devices.length&&!S.ipad)return null;const p=Plan.make(D,Object.assign({},S,{devices:S.devices.concat(Array(S.spots).fill({type:'spare'}))}));return [p.tall,p.height,S.style,S.devices.length,S.ipad,S.step]}""")
    if g.inner_text('#apart')=='Put together': g.click('#apart'); g.wait_for_timeout(2200)
    print(seed,h,g.inner_text('#size') if g.is_visible('#size') else None,log[-12:])

ph=['17','18_pro','18_pro_max','air','duo','16_plus','16_pro','16_pro_max','15_pro','15_pro_max']; pod=['pro_3','5','pro_2','pro_1']
def pieces(which):
    L=[]                    # file stem, part, params, sides (None or 'both')
    if which=='base':
        for N,S in(('round','round'),('block','blocky')):
            L+=[(f'{S}-base',f'{N}_base','',0),(f'{S}-root-hub',f'{N}_hub','',0),(f'{S}-root',f'{N}_root','',0),(f'{S}-ipad-level',f'{N}_ipad','',0),
             (f'{S}-single-level-75mm',f'{N}_module','height: 75 mm',0),(f'{S}-single-level-120mm',f'{N}_module','height: 120 mm',0),(f'{S}-double-level-75mm',f'{N}_twin','height: 75 mm',0),(f'{S}-double-level-120mm',f'{N}_twin','height: 120 mm',0),
             (f'{S}-magsafe-holder',f'{N}_magsafe','',1),(f'{S}-watch-holder',f'{N}_watch','',1),(f'{S}-iphone-cup-any-model',f'{N}_iphone_any','',1),(f'{S}-bend',f'{N}_bend','',0),(f'{S}-bough',f'{N}_bough','',1),(f'{S}-key-dish',f'{N}_cap','',0)]
        L+=[('blocky-key-dish-narrow','block_cap','width: 80 mm',0),('base-stopper','fill_stopper','',0),('click-tester','click_tester','',0),('top-pen-cup','top_pen_cup','',0),('top-hooks','top_hooks','',0),('top-charging-stand','top_stand','',0),('top-fir','top_fir','',0),('top-stepped-fir','top_step_fir','',0)]
        for v in(10.5,11,11.5,12,12.35): L.append((f"plug-rocker-{str(v).replace('.','-')}mm",'plug_rocker',f'plug_w: {v} mm',0))
        return L
    c=float(which); t=which.replace('.','-')+'mm'
    for N,S in(('round','round'),('block','blocky')):
        for k in ph:
            if k=='duo': L+=[(f'{S}-iphone-duo-case-{t}-right',f'{N}_iphone_duo',f'case_t: {which} mm',0),(f'{S}-iphone-duo-case-{t}-left',f'{N}_iphone_duo',f'case_t: {which} mm, port_side: -0.65 mm','L')]
            else: L.append((f"{S}-iphone-{k.replace('_','-')}-case-{t}",f'{N}_iphone_{k}',f'case_t: {which} mm',1))
        if c<=2.5: L+=[(f"{S}-airpods-{k.replace('_','-')}-case-{t}",f'{N}_airpods_{k}',f'case_t: {which} mm',1) for k in pod]
    return L

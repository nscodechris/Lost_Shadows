"""Per-hero equipment and materia, with lazy compatibility for pre-2.7 saves."""

def spells(h):
    return h.get('materia', {'fire': 0})

def slots(h,c):
    return sum(c.get(('weapon_powers',h.get(k,'')),[0,0,0,0])[3] for k in ('weapon','armor'))

def spell_name(name,ap,c):
    for suffix,threshold in [('3',1500),('2',500)]:
        if ap>=threshold and ('magic',name+suffix) in c:return name+suffix
    return name

def handle(s,action,c,scene,log):
    if not action.startswith(('buygear:','buyspell:','equip:','unequip:','sellgear:','sellspell:','equipspell:','unequipspell:','transfer:')):return False
    if s['phase'] not in ('town','explore') or scene in ('sleeping','chest','tic_tac_toe'):raise ValueError('Manage equipment outside encounters.')
    parts=action.split(':'); verb=parts[0]
    if len(parts)!=3 or parts[1] not in ('0','1'):raise ValueError('Select a hero and item.')
    h=s['party'][int(parts[1])]; name=parts[2]; gear=h.get('gear_bag',{}); materia=h.get('materia',{'fire':0}); reserve=h.get('materia_bag',{}); row=c.get(('weapon_powers',name)); spell=c.get(('magic',name))
    if verb in ('buygear','sellgear') and scene!='weapon_shop':raise ValueError('Visit Ophelia first.')
    if verb in ('buyspell','sellspell') and scene!='materia_shop':raise ValueError('Visit Mystica first.')
    def pay(price):
        if s['gil']<price:raise ValueError('Not enough gil.')
        s['gil']-=price
    if verb=='buygear':
        if not row or ('shop_buy',name) not in c:raise ValueError('Unknown gear.')
        pay(c['shop_buy',name][2]); gear[name]=gear.get(name,0)+1
    elif verb=='sellgear':
        if not gear.get(name) or ('shop_sell',name) not in c:raise ValueError('Unequip gear before selling.')
        gear[name]-=1;s['gil']+=c['shop_sell',name][2]
    elif verb=='equip':
        if not row or not gear.get(name):raise ValueError('Gear not owned.')
        slot=row[9]; old=h.get(slot); newslots=slots(h,c)-c.get(('weapon_powers',old),[0,0,0,0])[3]+row[3]
        if len(materia)>newslots:raise ValueError('Unequip materia to free slots first.')
        gear[name]-=1
        if old:gear[old]=gear.get(old,0)+1
        h[slot]=name
    elif verb=='unequip':
        if name not in ('armor','ring') or not h.get(name):raise ValueError('Cannot remove this gear.')
        old=h[name]
        if len(materia)>slots(h,c)-c.get(('weapon_powers',old),[0,0,0,0])[3]:raise ValueError('Unequip materia first.')
        gear[old]=gear.get(old,0)+1;h.pop(name)
    elif verb=='buyspell':
        if not spell or not isinstance(spell[3],int) or name in materia or name in reserve:raise ValueError('Unavailable or already owned.')
        pay(spell[3]);reserve[name]=0
    elif verb=='sellspell':
        if name not in reserve:raise ValueError('Unequip materia before selling.')
        price=c.get(('magic_sell',spell_name(name,reserve[name],c)))
        if not price:raise ValueError('Cannot sell this materia.')
        s['gil']+=price[1];reserve.pop(name)
    elif verb=='equipspell':
        if name not in reserve or name in materia or len(materia)>=slots(h,c):raise ValueError('No free materia slot or materia not owned.')
        materia[name]=reserve.pop(name)
    elif verb=='unequipspell':
        if name not in materia:raise ValueError('Not equipped.')
        reserve[name]=materia.pop(name)
    elif verb=='transfer':
        if not gear.get(name):raise ValueError('Only unequipped gear can be transferred.')
        other=s['party'][1-int(parts[1])].setdefault('gear_bag',{});other[name]=other.get(name,0)+1;gear[name]-=1
    h.update(gear_bag=gear,materia=materia,materia_bag=reserve)
    log(s,f'{h["name"]}: {verb} {name}.');return True

def available_casts(h,c):
    """Every learned rank, not just the highest automatically selected rank."""
    for name,ap in spells(h).items():
        for suffix,threshold in (('',0),('2',500),('3',1500)):
            rank=name+suffix
            if ap>=threshold and ('magic',rank) in c:
                yield name,rank

def resolve_cast(h,request,c):
    if request.startswith('cast:'):
        rank=request[5:]
        for name,learned in available_casts(h,c):
            if learned==rank:return name,rank
        raise ValueError('This materia rank has not been learned.')
    if request not in spells(h):raise ValueError('Equip this materia first.')
    return request,spell_name(request,spells(h)[request],c)

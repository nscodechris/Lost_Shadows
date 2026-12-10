"""Chapter I prices. Only original catalogue values are replaced; custom prices survive."""
PRICE_CHANGES={
 ('abreheim','ether'):(1,1500,120), ('abreheim','tent'):(1,3000,250),
 ('abreheim','phoenix_down'):(1,300,180), ('abreheim','silver_dust'):(1,150,90),
 ('shop_buy','light armor'):(2,3000,850), ('shop_sell','light armor'):(2,1500,425),
 ('shop_buy','heavy armor'):(2,7000,2400), ('shop_sell','heavy armor'):(2,3500,1200),
 ('shop_buy','the mark of the serpents'):(2,15000,2400), ('shop_sell','the mark of the serpents'):(2,7500,1200),
 ('shop_buy','silver ring'):(2,15000,2400), ('shop_sell','silver ring'):(2,7500,1200),
 ('magic','heal'):(3,3000,850), ('magic_sell','heal'):(1,1500,425),
}
def row(category,key,values):
    result=list(values)
    change=PRICE_CHANGES.get((category,key))
    if change:
        i,old,new=change
        if result[i]==old:result[i]=new
    return result

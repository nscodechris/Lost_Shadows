"""Chapter I price tiers. Accept both legacy and v4.2.0 stock values.
Custom catalogue overrides remain intact; existing wallets are never changed."""
PRICE_CHANGES={
 ('abreheim','ether'):(1,(1500,120),350),
 ('abreheim','tent'):(1,(3000,250),650),
 ('abreheim','phoenix_down'):(1,(300,180),300),
 ('abreheim','silver_dust'):(1,(150,90),150),
 ('shop_buy','light armor'):(2,(3000,850),1600),
 ('shop_sell','light armor'):(2,(1500,425),800),
 ('shop_buy','heavy armor'):(2,(7000,2400),4500),
 ('shop_sell','heavy armor'):(2,(3500,1200),2250),
 ('shop_buy','the mark of the serpents'):(2,(15000,2400),10000),
 ('shop_sell','the mark of the serpents'):(2,(7500,1200),5000),
 ('shop_buy','silver ring'):(2,(15000,2400),8000),
 ('shop_sell','silver ring'):(2,(7500,1200),4000),
 ('shop_buy','excalibur'):(2,(5000,),7500),
 ('shop_sell','excalibur'):(2,(2500,),3750),
 ('magic','heal'):(3,(3000,850),1800),
 ('magic_sell','heal'):(1,(1500,425),900),
}
def row(category,key,values):
    result=list(values)
    change=PRICE_CHANGES.get((category,key))
    if change:
        i,old,new=change
        if result[i] in old:result[i]=new
    return result

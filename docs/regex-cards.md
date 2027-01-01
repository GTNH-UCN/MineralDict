# GTNH 2.9.2 矿辞卡粘贴清单

每台机器只装一张。复制对应代码块整行，从 `^` 到 `$`，无需转义。旧卡整组停用。
粉碎机共用所有入口和研磨阶段。独居石、秘银、镍、铂金属矿走粉碎 → 水洗 → 粉碎 → 离心。
铱、陨铁、锇、铂矿石和硫铂矿走粉碎 → 水洗 → 热力离心 → 粉碎。
化学浸洗机不供汞，其他浴液按[换卡清单](regex-review.md#换卡清单)配置。
普通粉中仅硫铂矿粉进工业离心机（下方离心机卡）。
仅按 2.9.2 核定。换版本或新增矿辞后先[重新验收](regex-review.md#文件与复跑)。
此页由 `tools/generate_regex.py` 与 JSON 同步生成。

## 粉碎机（994 字符）

```text
^((ore(?!Alp|Anu|Ast|Barn|Blackg|BlueI|Callisto(?!Ice$)|Cere|Dei|Deeps|Enc|End|Europa|Gan|Ha|Hor|Io|Mak|Mer|Miran|Moo|Netherr|Ob|Pac|Phob|(Basalt|Pluto|Titan)[A-Z]|Prot|Redg|Se|Sm|TC|Trito|Tuf|Ve[gn])|rawOre|variantOre(?!Ag|BA|Cerit|Fa|Flu|Hi|Hu|Ira|Ko|Lau|Ole|Oru|Ra|Run|Wi|.*(-|F$|Ox|Zir|ai|beri|cer|chr|cr|eC|eR|eY|ei|em|epe|eta|gi|hR|hani|hin|hs|ial|ian|ii|iol|muti|nci|no|oi|oq|ors|rnit|rr|tanit))|crushed(Centrifuged|Purified(?!Amb|BA|Bau|Cha|Ci|Coa|Dil|Fa|Fo|J|Lap|Lig|Mal|Me|Nit|Ol|Os|Pyri|Salt$|Sod|Tho|Tib|Tin|Vi|.*(Ai|Wa|ald|ale|amo|by|dE|dO|dZ|dum|epi|hl|hys|inum$|iol|ire|kS|lus|mP|muti|nin|nz|o-|oo|pa|rS|ranium$|rg|ridium$|tR|tY|terite$|tzi|z$|zu))))(?!Cop|Deb|Fli|Kn|Mar|Meth|Quartz$|Ste|Sto|b|.*(Dio|Sl|dP|dot|dus|eI|eRe|gen|k$|luorite$|mC|minu|mm|nds|ntit|nw|nyCa|salt$|vium$))[A-Z].*|ore(Small(BA|Fa|Hu|Ole|Oru|Tem|.*(-|Ox|Res|beri|dZ|gi|gu|hen|hs|ian|iol|iz|j|mMe|muti|nop|oq|orn|ors|thin)).*|(HeeEndPowder|HeeIgneousRock|HeeStardust|Steel))|crushed(Cerit|Gl|Lepe|Myt|X).*)$
```

## 洗矿机（水洗）（371 字符）

```text
^crushed(?!Purified|Centrifuged|(AnyCarbon|Basalt|BauxiteSlag|Cerite|CertusQuartz|Copper|Endstone|Flerovium|Flint|Fluorite|FluoriteF|Glauconite|GlauconiteSand|GraniteBlack|GraniteRed|HeeEndPowder|HeeIgneousRock|HeeStardust|Ilmenite|Knightmetal|LanthanumChloride|Lepersonnite|Marble|Mytryl|Netherrack|Oilsands|PineMaterial|Redrock|Steel|Stone|Xenotime|berryIron)$)[A-Z].*$
```

## 化学浸洗机（72 字符）

```text
^(crushed(CertusQuartz|FluoriteF|Ilmenite)|crushedPurified(Lepidolite))$
```

## 热力离心机（117 字符）

```text
^(crushedPurified(Bauxite|Chalcopyrite|Cooperite|Iridium|MeteoricIron|Osmium|Platinum|Pyrite|Pyrochlore|Pyrolusite))$
```

## 离心机（351 字符）

```text
^dust(Cooperite|(Impure|Pure)(?!(AnyCarbon|Basalt|BauxiteSlag|Copper|Endstone|Flerovium|Flint|Fluorite|GraniteBlack|GraniteRed|HeeEndPowder|HeeIgneousRock|HeeStardust|Knightmetal|LanthanumChloride|Marble|Netherrack|Oilsands|Redrock|Steel|Stone|berryIron)$)[A-Z].*|Impure(Basalt|Endstone|Flint|GraniteBlack|GraniteRed|Marble|Netherrack|Redrock|Stone))$
```

## 筛选机（706 字符）

```text
^(crushedPurified(Amber|Amethyst|Apatite|BArTiMaEuSNeK|Bismutite|BlueTopaz|Cassiterite|CertusQuartz|ChargedCertusQuartz|Chromo-Alumino-Povondraite|Cinnabar|Coal|Diamond|Dilithium|Emerald|Fayalite|Firestone|Fluor-Buergerite|Fluorspar|FoolsRuby|Force|Forcicium|Forcillium|Forsterite|GarnetRed|GarnetYellow|GreenSapphire|Hedenbergite|InfusedAir|InfusedEarth|InfusedEntropy|InfusedFire|InfusedOrder|InfusedWater|Jade|Jasper|Lapis|Lazurite|Lignite|Malachite|NetherQuartz|NetherStar|Niter|Olenite|Olivine|Opal|Orundum|Prasiolite|Quartzite|RedZircon|RockSalt|Ruby|Salt|Sapphire|Sodalite|Spodumene|Tanzanite|Thorianite|Thorium|Tiberium|Tin|Topaz|TricalciumPhosphate|Uraninite|Uranium|Vanadio-Oxy-Dravite|Vinteum))$
```

## 化学反应釜（铟富集）（38 字符）

```text
^(crushedPurified(Galena|Sphalerite))$
```

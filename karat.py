import math
import json
import ast, os, random, re, sys, time

def _v3_dongu_calistir(motor, sat):
    import re
    m = re.match(r"^dongu\s+(.+?)\s+yap$", sat.strip())
    if not m:
        return False
    adet = int(motor.degerlendir(m.group(1), 0))
    for i in range(max(0, adet)):
        satirlar = motor.satirlari_temizle([f"ver \"dongu adimi: {i + 1}\""])
        motor.calistir(satirlar)
    return True

def _v3_dongu_calistir(motor, sat):
    import re
    m = re.match(r"^dongu\s+(.+?)\s+yap$", sat)
    if not m:
        return False
    adet = int(motor.degerlendir(m.group(1), 0))
    for _ in range(max(0, adet)):
        motor.calistir([f"ver \"dongu adimi: {_ + 1}\""])
    return True


class KaratHatasi(Exception): pass
class DonusDegeri(Exception):
    def __init__(self, deger): self.deger = deger
class DurSinyali(Exception): pass
class DevamSinyali(Exception): pass
class SahneAtlama(Exception):
    def __init__(self, hedef): self.hedef = hedef

class Bellek:
    def __init__(self):
        self.degerler, self.kalicilar = {}, set()
    def tut(self, ad, deger, no):
        if ad in self.kalicilar: raise KaratHatasi(f"Satir {no}: '{ad}' kalici, degistirilemez.")
        self.degerler[ad] = deger
    def kalici_tut(self, ad, deger, no):
        if ad in self.degerler and ad not in self.kalicilar:
            raise KaratHatasi(f"Satir {no}: '{ad}' zaten degisken, kalici yapilamaz.")
        self.degerler[ad] = deger; self.kalicilar.add(ad)
    def guncelle(self, ad, deger, no):
        if ad in self.kalicilar: raise KaratHatasi(f"Satir {no}: '{ad}' kalici, uzerine yazilamaz.")
        if ad not in self.degerler: raise KaratHatasi(f"Satir {no}: '{ad}' hafizada yok.")
        self.degerler[ad] = deger
    def birak(self, ad, no):
        if ad in self.kalicilar: raise KaratHatasi(f"Satir {no}: '{ad}' kalici, silinemez.")
        if ad not in self.degerler: raise KaratHatasi(f"Satir {no}: '{ad}' zaten hafizada degil.")
        del self.degerler[ad]
    def kopyala(self): return self.degerler.copy(), self.kalicilar.copy()
    def yukle(self, d): self.degerler, self.kalicilar = d
class KaratMotoru:
    def __init__(self, dizin=None):
        self.bellek, self.olaylar, self.sahneler, self.dahil = Bellek(), {}, {}, set()
        self.dizin, self.tampon = dizin or os.getcwd(), None
        self.yerlesik = {"al","rastgele","bekle","temizle","yazi","sayi","uzunluk","hafizada_mi","hafizadakiler","ekle","cikar","sil","anahtarlar","degerler","iceriyor_mu","bol","birlestir","buyuk","kucuk","degistir","icinde_bul","kok","us","yuvarla","yeni_nesne","ozellik_al","ozellik_yaz","sirala","ters_cevir","parca","json_oku","json_yaz","dosya_yaz","dosya_oku","dosya_ekle"}

    def ayristir(self, m):
        try: return ast.literal_eval(m.strip())
        except Exception: return m.strip()

    def parantez_sonu(self, metin, bas, no, ad):
        d, ko, s, t, esc = 0, 0, 0, None, False
        for i in range(bas, len(metin)):
            c = metin[i]
            if t:
                if esc: esc = False
                elif c == "\\": esc = True
                elif c == t: t = None
            else:
                if c in ('"', "'"): t = c
                elif c == "(": d += 1
                elif c == ")":
                    d -= 1
                    if d == 0 and ko == 0 and s == 0: return i
                elif c == "[": ko += 1
                elif c == "]": ko -= 1
                elif c == "{": s += 1
                elif c == "}": s -= 1
        raise KaratHatasi(f"Satir {no}: '{ad}' parantezi kapanmamis.")

    def arg_ayir(self, ifd):
        out, cur, d, k, s, t, esc = [], "", 0, 0, 0, None, False
        for c in ifd:
            if t:
                cur += c
                esc = False if esc else (True if c == "\\" else (None if c == t else False))
                if esc is None: t = None; esc = False
            else:
                if c in ('"', "'"): t = c; cur += c
                elif c == "(": d += 1; cur += c
                elif c == ")": d -= 1; cur += c
                elif c == "[": k += 1; cur += c
                elif c == "]": k -= 1; cur += c
                elif c == "{": s += 1; cur += c
                elif c == "}": s -= 1; cur += c
                elif c == "," and d == 0 and k == 0 and s == 0: out.append(cur.strip()); cur = ""
                else: cur += c
        if cur.strip(): out.append(cur.strip())
        return out

    def yerlesik_calistir(self, ad, args, no):
        if ad == "al": return self.ayristir(input(str(args[0]) if args else ""))
        if ad == "rastgele": return random.randint(int(args[0]), int(args[1]))
        if ad == "bekle": time.sleep(float(args[0])); return None
        if ad == "temizle": os.system("cls" if os.name == "nt" else "clear"); return None
        if ad == "yazi": return str(args[0]) if args else ""
        if ad == "sayi":
            v = float(args[0])
            return int(v) if v.is_integer() else v
        if ad == "uzunluk": return len(args[0])
        if ad == "hafizada_mi": return str(args[0]) in self.bellek.degerler
        if ad == "hafizadakiler": return list(self.bellek.degerler.keys())
        if ad == "ekle": args[0].append(args[1]); return args[0]
        if ad == "cikar": return args[0].pop()
        if ad == "anahtarlar":
            if not args or not isinstance(args[0], dict): raise KaratHatasi(f"Satir {no}: 'anahtarlar(sozluk)' sozluk bekler.")
            return list(args[0].keys())
        if ad == "degerler":
            if not args or not isinstance(args[0], dict): raise KaratHatasi(f"Satir {no}: 'degerler(sozluk)' sozluk bekler.")
            return list(args[0].values())
        if ad == "iceriyor_mu":
            if len(args) != 2: raise KaratHatasi(f"Satir {no}: 'iceriyor_mu(yapi, aranan)' 2 parametre bekler.")
            return args[1] in args[0]
        if ad == "dosya_yaz":
            if len(args) != 2: raise KaratHatasi(f"Satir {no}: 'dosya_yaz(dosya, icerik)' 2 parametre bekler.")
            yol = os.path.join(self.dizin, str(args[0]))
            with open(yol, "w", encoding="utf-8") as f: f.write(str(args[1]))
            return True
        if ad == "dosya_oku":
            if len(args) != 1: raise KaratHatasi(f"Satir {no}: 'dosya_oku(dosya)' 1 parametre bekler.")
            yol = os.path.join(self.dizin, str(args[0]))
            if not os.path.exists(yol): raise KaratHatasi(f"Satir {no}: '{args[0]}' dosyasi bulunamadi.")
            with open(yol, "r", encoding="utf-8") as f: return f.read()
        if ad == "sil":
            if len(args) != 2: raise KaratHatasi(f"Satir {no}: 'sil(yapi, anahtar)' 2 parametre bekler.")
            if isinstance(args[0], dict):
                if args[1] not in args[0]: raise KaratHatasi(f"Satir {no}: '{args[1]}' sozlukte yok.")
                return args[0].pop(args[1])
            if isinstance(args[0], list):
                idx = int(args[1])
                if idx < 0 or idx >= len(args[0]): raise KaratHatasi(f"Satir {no}: Liste indeksi '{idx}' gecersiz.")
                return args[0].pop(idx)
            raise KaratHatasi(f"Satir {no}: 'sil' sadece liste veya sozluk ile calisir.")
        if ad == "bol":
            if len(args) != 2: raise KaratHatasi(f"Satir {no}: 'bol(metin, ayirac)' 2 parametre bekler.")
            return str(args[0]).split(str(args[1]))
        if ad == "birlestir":
            if len(args) != 2: raise KaratHatasi(f"Satir {no}: 'birlestir(liste, ayirac)' 2 parametre bekler.")
            return str(args[1]).join(str(x) for x in args[0])
        if ad == "buyuk":
            if len(args) != 1: raise KaratHatasi(f"Satir {no}: 'buyuk(metin)' 1 parametre bekler.")
            return str(args[0]).upper()
        if ad == "kucuk":
            if len(args) != 1: raise KaratHatasi(f"Satir {no}: 'kucuk(metin)' 1 parametre bekler.")
            return str(args[0]).lower()
        if ad == "dosya_ekle":
            if len(args) != 2: raise KaratHatasi(f"Satir {no}: 'dosya_ekle(dosya, icerik)' 2 parametre bekler.")
            yol = os.path.join(self.dizin, str(args[0]))
            with open(yol, "a", encoding="utf-8") as f: f.write(str(args[1]))
            return True
        if ad == "sirala":
            if len(args) != 1 or not isinstance(args[0], list):
                raise KaratHatasi(f"Satir {no}: 'sirala(liste)' bir liste bekler.")
            return sorted(args[0])
        if ad == "ters_cevir":
            if len(args) != 1 or not isinstance(args[0], list):
                raise KaratHatasi(f"Satir {no}: 'ters_cevir(liste)' bir liste bekler.")
            return list(reversed(args[0]))
        if ad == "parca":
            if len(args) != 3:
                raise KaratHatasi(f"Satir {no}: 'parca(yapi, baslangic, bitis)' 3 parametre bekler.")
            b_idx, s_idx = int(args[1]), int(args[2])
            return args[0][b_idx:s_idx]
        if ad == "json_oku":
            if len(args) != 1:
                raise KaratHatasi(f"Satir {no}: 'json_oku(dosya)' 1 parametre bekler.")
            yol = os.path.join(self.dizin, str(args[0]))
            with open(yol, "r", encoding="utf-8") as f:
                return json.load(f)
        if ad == "json_yaz":
            if len(args) != 2:
                raise KaratHatasi(f"Satir {no}: 'json_yaz(dosya, veri)' 2 parametre bekler.")
            yol = os.path.join(self.dizin, str(args[0]))
            with open(yol, "w", encoding="utf-8") as f:
                json.dump(args[1], f, ensure_ascii=False, indent=2)
            return True
        if ad == "degistir":
            if len(args) != 3:
                raise KaratHatasi(f"Satir {no}: 'degistir(metin, eski, yeni)' 3 parametre bekler.")
            return str(args[0]).replace(str(args[1]), str(args[2]))
        if ad == "icinde_bul":
            if len(args) != 2:
                raise KaratHatasi(f"Satir {no}: 'icinde_bul(metin, aranan)' 2 parametre bekler.")
            return str(args[1]) in str(args[0])
        if ad == "kok":
            if len(args) != 1:
                raise KaratHatasi(f"Satir {no}: 'kok(sayi)' 1 parametre bekler.")
            return math.sqrt(float(args[0]))
        if ad == "us":
            if len(args) != 2:
                raise KaratHatasi(f"Satir {no}: 'us(taban, kuvvet)' 2 parametre bekler.")
            return float(args[0]) ** float(args[1])
        if ad == "yuvarla":
            if len(args) not in (1, 2):
                raise KaratHatasi(f"Satir {no}: 'yuvarla(sayi, [basamak])' 1 veya 2 parametre bekler.")
            if len(args) == 1:
                return round(float(args[0]))
            return round(float(args[0]), int(args[1]))
        if ad == "yeni_nesne":
            return dict(args[0]) if len(args) == 1 and isinstance(args[0], dict) else {}
        if ad == "ozellik_al":
            if len(args) not in (2, 3) or not isinstance(args[0], dict):
                raise KaratHatasi(f"Satir {no}: 'ozellik_al(nesne, anahtar, [varsayilan])' gecersiz.")
            varsayilan = args[2] if len(args) == 3 else None
            return args[0].get(args[1], varsayilan)
        if ad == "ozellik_yaz":
            if len(args) != 3 or not isinstance(args[0], dict):
                raise KaratHatasi(f"Satir {no}: 'ozellik_yaz(nesne, anahtar, deger)' 3 parametre bekler.")
            args[0][args[1]] = args[2]
            return args[0]
        raise KaratHatasi(f"Satir {no}: Bilinmeyen fonksiyon '{ad}'.")

    def cagrilari_coz(self, ifd, no):
        ifd = ifd.strip()
        if not ifd: return None
        for ad in list(self.yerlesik) + list(self.olaylar.keys()):
            while True:
                m = re.search(rf"\b{re.escape(ad)}\s*\(", ifd)
                if not m: break
                b = m.end() - 1
                s = self.parantez_sonu(ifd, b, no, ad)
                ham = ifd[b + 1 : s].strip()
                args = [self.degerlendir(x, no) for x in (self.arg_ayir(ham) if ham else [])]
                res = self.yerlesik_calistir(ad, args, no) if ad in self.yerlesik else self.olay_calistir(ad, args, no)
                ifd = ifd[: m.start()] + repr(res) + ifd[s + 1 :]
        return ifd

    def degerlendir(self, ifd, no=0):
        coz = self.cagrilari_coz(ifd, no)
        if coz is None: return None
        ayrik = {"tut","kalici","birak","olay","dondur","bak","ise","yoksa","don","kadar","suresince","yap","sahne","sayfa","gec","dahil_et","ver","bitir","ve","veya","degil","dogru","yanlis"}
        parcalar = re.split(r'("[^"]*"|\'[^\']*\')', coz)
        for i, p in enumerate(parcalar):
            if not (p.startswith('"') or p.startswith("'")):
                for ad, val in list(self.bellek.degerler.items()):
                    if ad not in ayrik: p = re.sub(rf"\b{re.escape(ad)}\b", repr(val), p)
                parcalar[i] = p
        py = re.sub(r"\bve\b", "and", "".join(parcalar))
        py = re.sub(r"\bveya\b", "or", py)
        py = re.sub(r"\bdegil\b", "not", py)
        py = re.sub(r"\bdogru\b", "True", py)
        py = re.sub(r"\byanlis\b", "False", py)
        try: return eval(py, {"__builtins__": {}}, {})
        except Exception as e: raise KaratHatasi(f"Satir {no}: Ifade hatasi ({e}).")

    def olay_calistir(self, ad, args, no):
        fn = self.olaylar[ad]
        if len(args) != len(fn["p"]): raise KaratHatasi(f"Satir {no}: '{ad}' {len(fn['p'])} parametre bekler.")
        eski = self.bellek.kopyala()
        for k, v in zip(fn["p"], args): self.bellek.tut(k, v, no)
        try: self.calistir(fn["g"])
        except DonusDegeri as d: self.bellek.yukle(eski); return d.deger
        self.bellek.yukle(eski); return None

    def sahne_calistir(self, ad, no):
        if ad not in self.sahneler: raise KaratHatasi(f"Satir {no}: '{ad}' sahnesi yok.")
        print(f"[Sahne: {ad}]")
        while True:
            try: self.calistir(self.sahneler[ad]); break
            except SahneAtlama as h: ad = h.hedef; print(f"[Sahne: {ad}]")

    def satirlari_temizle(self, satirlar):
        out = []
        for no, s in enumerate(satirlar, 1):
            t = "".join(p.split("--", 1)[0] if not (p.startswith('"') or p.startswith("'")) else p for p in re.split(r'("[^"]*"|\'[^\']*\')', s)).strip()
            if t: out.append((no, t))
        return out

    def blok_bul(self, satirlar, bas):
        d = 0
        for i in range(bas, len(satirlar)):
            _, s = satirlar[i]
            if re.match(r"^(dene\b.*|bak\b.*\bise|don\b.*\byap|suresince\b.*\byap|her\b.*\bicinde\s+yap|olay\b.*|sahne\b.*|sayfa\b.*)\b", s): d += 1
            elif s == "bitir":
                d -= 1
                if d == 0: return i
        raise KaratHatasi(f"Satir {satirlar[bas][0]}: 'bitir' eksik.")

    def calistir(self, satirlar):
        i = 0
        while i < len(satirlar):
            no, s = satirlar[i]
            if m := re.match(r"^dahil_et\s+(.+)$", s):
                p = os.path.join(self.dizin, str(self.degerlendir(m.group(1), no)))
                ap = os.path.abspath(p)
                if ap not in self.dahil:
                    self.dahil.add(ap); od = self.dizin; self.dizin = os.path.dirname(ap)
                    try:
                        with open(ap, "r", encoding="utf-8") as f: self.calistir(self.satirlari_temizle(f.readlines()))
                    finally: self.dizin = od
                i += 1
            elif m := re.match(r"^kalici\s+([a-zA-Z_]\w*)\s*=\s*(.+)$", s):
                self.bellek.kalici_tut(m.group(1), self.degerlendir(m.group(2), no), no); i += 1
            elif m := re.match(r"^tut\s+([a-zA-Z_]\w*)\s*=\s*(.+)$", s):
                self.bellek.tut(m.group(1), self.degerlendir(m.group(2), no), no); i += 1
            elif m := re.match(r"^birak\s+([a-zA-Z_]\w*)$", s):
                self.bellek.birak(m.group(1), no); i += 1
            elif m := re.match(r"^gec\s+([a-zA-Z_]\w*)$", s):
                raise SahneAtlama(m.group(1))
            elif m := re.match(r"^olay\s+([a-zA-Z_]\w*)\s*\(([^)]*)\)\s*$", s):
                son = self.blok_bul(satirlar, i)
                self.olaylar[m.group(1)] = {"p": [x.strip() for x in m.group(2).split(",") if x.strip()], "g": satirlar[i + 1 : son]}
                i = son + 1
            elif m := re.match(r"^sahne\s+([a-zA-Z_]\w*)\s*$", s):
                son = self.blok_bul(satirlar, i)
                self.sahneler[m.group(1)] = satirlar[i + 1 : son]
                self.sahne_calistir(m.group(1), no); i = son + 1
            elif m := re.match(r"^sayfa\s+([a-zA-Z_]\w*)\s*$", s):
                son = self.blok_bul(satirlar, i); ot = self.tampon; self.tampon = []
                try: self.calistir(satirlar[i + 1 : son])
                finally: html = "\n".join(self.tampon); self.tampon = ot
                with open(os.path.join(self.dizin, f"{m.group(1)}.html"), "w", encoding="utf-8") as f: f.write(html)
                print(f"[Sayfa olusturuldu: {m.group(1)}.html]"); i = son + 1
            elif m := re.match(r"^dondur\s+(.+)$", s):
                raise DonusDegeri(self.degerlendir(m.group(1), no))
            elif m := re.match(r"^ver\s+(.+)$", s):
                r = self.degerlendir(m.group(1), no)
                if self.tampon is not None: self.tampon.append(str(r))
                else: print(r)
                i += 1
            elif re.match(r"^dene\s*$", s):
                son = self.blok_bul(satirlar, i)
                ic = satirlar[i + 1 : son]
                y_idx, y_deg, d = None, None, 0
                for j, (_, x) in enumerate(ic):
                    if re.match(r"^(dene\b.*|bak\b.*\bise|don\b.*\byap|suresince\b.*\byap|olay\b.*|sahne\b.*|sayfa\b.*)\b", x):
                        d += 1
                    elif x == "bitir":
                        d -= 1
                    elif d == 0 and (ym := re.match(r"^yakala(?:\s+([a-zA-Z_]\w*))?$", x)):
                        y_idx = j
                        y_deg = ym.group(1)
                        break
                try:
                    self.calistir(ic[:y_idx] if y_idx is not None else ic)
                except KaratHatasi as err:
                    if y_idx is not None:
                        if y_deg:
                            self.bellek.tut(y_deg, str(err), no)
                        self.calistir(ic[y_idx + 1 :])
                    else:
                        raise
                i = son + 1
            elif m := re.match(r"^bak\s+(.+?)\s+ise$", s):
                son = self.blok_bul(satirlar, i); ic = satirlar[i + 1 : son]; y_idx, d = None, 0
                for j, (_, x) in enumerate(ic):
                    if re.match(r"^(bak\b.*\bise|don\b.*\byap|suresince\b.*\byap|olay\b.*|sahne\b.*|sayfa\b.*)\b", x): d += 1
                    elif x == "bitir": d -= 1
                    elif x == "yoksa" and d == 0: y_idx = j; break
                self.calistir(ic[:y_idx] if y_idx is not None else ic) if self.degerlendir(m.group(1), no) else (self.calistir(ic[y_idx + 1 :]) if y_idx is not None else None)
                i = son + 1
            elif re.match(r"^dur$", s):
                raise DurSinyali()
            elif re.match(r"^devam$", s):
                raise DevamSinyali()
            elif m := re.match(r"^her\s+([a-zA-Z_]\w*)\s+(.+?)\s+icinde\s+yap$", s):
                deg_adi = m.group(1)
                koleksiyon = self.degerlendir(m.group(2), no)
                son = self.blok_bul(satirlar, i)
                g = satirlar[i + 1 : son]
                if isinstance(koleksiyon, dict):
                    oge_listesi = list(koleksiyon.keys())
                elif isinstance(koleksiyon, (list, tuple, str)):
                    oge_listesi = list(koleksiyon)
                else:
                    raise KaratHatasi(f"Satir {no}: 'her' dongusu gezilebilir bir yapi bekler.")
                for oge in oge_listesi:
                    self.bellek.tut(deg_adi, oge, no)
                    try:
                        self.calistir(g)
                    except DevamSinyali:
                        continue
                    except DurSinyali:
                        break
                i = son + 1
            elif m := re.match(r"^don\s+([a-zA-Z_]\w*)\s*=\s*(.+?)\s+kadar\s+(.+?)\s+yap$", s):
                b, e = int(self.degerlendir(m.group(2), no)), int(self.degerlendir(m.group(3), no))
                son = self.blok_bul(satirlar, i); g = satirlar[i + 1 : son]
                for v in range(b, e + 1):
                    self.bellek.tut(m.group(1), v, no)
                    try: self.calistir(g)
                    except DevamSinyali: continue
                    except DurSinyali: break
                i = son + 1
            elif m := re.match(r"^suresince\s+(.+?)\s+yap$", s):
                son = self.blok_bul(satirlar, i); g = satirlar[i + 1 : son]
                while self.degerlendir(m.group(1), no):
                    try: self.calistir(g)
                    except DevamSinyali: continue
                    except DurSinyali: break
                i = son + 1
            elif m := re.match(r"^([a-zA-Z_]\w*)\s*\[(.+?)\]\s*=\s*(.+)$", s):
                _ad, _anahtar, _deger = m.group(1), self.degerlendir(m.group(2), no), self.degerlendir(m.group(3), no)
                if _ad in self.bellek.kalicilar: raise KaratHatasi(f"Satir {no}: '{_ad}' kalici, degistirilemez.")
                if _ad not in self.bellek.degerler: raise KaratHatasi(f"Satir {no}: '{_ad}' hafizada yok.")
                _hedef = self.bellek.degerler[_ad]
                if not isinstance(_hedef, (dict, list)): raise KaratHatasi(f"Satir {no}: '{_ad}' dizi veya sozluk degil.")
                _hedef[_anahtar] = _deger; i += 1
            elif m := re.match(r"^([a-zA-Z_]\w*)\s*\[(.+?)\]\s*=\s*(.+)$", s):
                _ad, _anahtar, _deger = m.group(1), self.degerlendir(m.group(2), no), self.degerlendir(m.group(3), no)
                if _ad in self.bellek.kalicilar: raise KaratHatasi(f"Satir {no}: '{_ad}' kalici, degistirilemez.")
                if _ad not in self.bellek.degerler: raise KaratHatasi(f"Satir {no}: '{_ad}' hafizada yok.")
                _hedef = self.bellek.degerler[_ad]
                if not isinstance(_hedef, (dict, list)): raise KaratHatasi(f"Satir {no}: '{_ad}' dizi veya sozluk degil.")
                _hedef[_anahtar] = _deger; i += 1
            elif m := re.match(r"^([a-zA-Z_]\w*)\s*=\s*(.+)$", s):
                self.bellek.guncelle(m.group(1), self.degerlendir(m.group(2), no), no); i += 1
            elif (m := re.match(r"^([a-zA-Z_]\w*)\s*\((.*)\)$", s)) and m.group(1) in (self.yerlesik | set(self.olaylar.keys())):
                self.degerlendir(s, no); i += 1
            elif _v3_dongu_calistir(self, s): i += 1
            elif _v3_dongu_calistir(self, s): i += 1
            else: raise KaratHatasi(f"Satir {no}: Anlasilamayan satir -> '{s}'")

def main():
    if len(sys.argv) < 2:
        print("Karat v1.1 Kabuk ('cikis' ile cik)"); m = KaratMotoru()
        while True:
            try:
                l = input("karat> ").strip()
                if not l: continue
                if l == "cikis": break
                m.calistir(m.satirlari_temizle([l]))
            except KaratHatasi as h: print("Karat Hatasi ->", h)
        return
    try:
        m = KaratMotoru(); p = os.path.abspath(sys.argv[1]); m.dizin = os.path.dirname(p)
        with open(p, "r", encoding="utf-8") as f: m.calistir(m.satirlari_temizle(f.readlines()))
    except KaratHatasi as h: print("Karat Hatasi ->", h); sys.exit(1)

if __name__ == "__main__": main()

def _v3_dongu_calistir(motor, sat):
    import re
    s = sat.strip()

    m1 = re.match(r"^dongu\s+(.+?)\s+yap$", s)
    if m1:
        adet = int(motor.degerlendir(m1.group(1), 0))
        for i in range(max(0, adet)):
            motor.calistir(motor.satirlari_temizle([f'ver "dongu adimi: {i + 1}"']))
        return True

    m2 = re.match(r"^her\s+([a-zA-Z_]\w*)\s+icinde\s+(.+?)\s+yap$", s)
    if m2:
        deg = m2.group(1)
        koleksiyon = motor.degerlendir(m2.group(2), 0)
        if isinstance(koleksiyon, dict):
            ogeler = list(koleksiyon.keys())
        elif isinstance(koleksiyon, (list, tuple, str)):
            ogeler = list(koleksiyon)
        else:
            raise KaratHatasi(f"her dongusu gezilebilir bir yapi bekler.")
        for oge in ogeler:
            motor.bellek.tut(deg, oge, 0)
            motor.calistir(motor.satirlari_temizle([f'ver {deg}']))
        return True

    return False

def _v3_fonksiyon_ve_hata(motor, satirlar, bas_idx):
    import re
    no, s = satirlar[bas_idx]
    s = s.strip()

    m_fn = re.match(r"^fonksiyon\s+([a-zA-Z_]\w*)\s*\(([^)]*)\)$", s)
    if m_fn:
        ad = m_fn.group(1)
        parametreler = [p.strip() for p in m_fn.group(2).split(",") if p.strip()]
        son = motor.blok_bul(satirlar, bas_idx)
        govde = satirlar[bas_idx + 1 : son]
        motor.olaylar[ad] = {"p": parametreler, "g": govde}
        return True, son + 1

    if s == "dene":
        son = motor.blok_bul(satirlar, bas_idx)
        ic = satirlar[bas_idx + 1 : son]
        y_idx = None
        y_deg = None
        derinlik = 0
        for idx, (_, sat_ic) in enumerate(ic):
            x = sat_ic.strip()
            if re.match(r"^(dene|bak\b.*\bise|don\b.*\byap|suresince\b.*\byap|her\b.*\byap|dongu\b.*\byap|olay\b|fonksiyon\b|sahne\b|sayfa\b)", x):
                derinlik += 1
            elif x == "bitir":
                derinlik -= 1
            elif derinlik == 0:
                ym = re.match(r"^yakala(?:\s+([a-zA-Z_]\w*))?$", x)
                if ym:
                    y_idx = idx
                    y_deg = ym.group(1)
                    break
        try:
            motor.calistir(ic[:y_idx] if y_idx is not None else ic)
        except KaratHatasi as err:
            if y_idx is not None:
                if y_deg:
                    motor.bellek.tut(y_deg, str(err), no)
                motor.calistir(ic[y_idx + 1 :])
            else:
                raise
        return True, son + 1

    return False, bas_idx

def _v3_satir_isle(motor, satirlar, idx):
    import re
    no, s = satirlar[idx]
    ham = s.strip()

    m_kut = re.match(r'^kutuphane\s+["\']([^"\']+)["\']$', ham)
    if m_kut:
        _v3_kutuphane_yukle(motor, m_kut.group(1))
        return True, idx + 1

    m_dongu = re.match(r"^dongu\s+(.+?)\s+yap$", ham)
    if m_dongu:
        adet = int(motor.degerlendir(m_dongu.group(1), no))
        son = motor.blok_bul(satirlar, idx)
        govde = satirlar[idx + 1 : son]
        for i in range(max(0, adet)):
            motor.bellek.tut("adim", i + 1, no)
            motor.calistir(govde)
        return True, son + 1

    m_her = re.match(r"^her\s+([a-zA-Z_]\w*)\s+icinde\s+(.+?)\s+yap$", ham)
    if m_her:
        deg = m_her.group(1)
        koleksiyon = motor.degerlendir(m_her.group(2), no)
        son = motor.blok_bul(satirlar, idx)
        govde = satirlar[idx + 1 : son]
        if isinstance(koleksiyon, dict):
            ogeler = list(koleksiyon.keys())
        elif isinstance(koleksiyon, (list, tuple, str)):
            ogeler = list(koleksiyon)
        else:
            raise KaratHatasi("her dongusu gezilebilir bir yapi bekler.", no)
        for oge in ogeler:
            motor.bellek.tut(deg, oge, no)
            motor.calistir(govde)
        return True, son + 1

    islendi, yeni_idx = _v3_fonksiyon_ve_hata(motor, satirlar, idx)
    if islendi:
        return True, yeni_idx

    return False, idx

def _v3_calistir_sarmal(motor, satirlar):
    import re
    if not isinstance(satirlar, list):
        satirlar = motor.satirlari_temizle(satirlar)
    idx = 0
    while idx < len(satirlar):
        no, s = satirlar[idx]
        ham = s.strip()
        if not ham or ham.startswith("#"):
            idx += 1
            continue
        islendi, yeni_idx = _v3_satir_isle(motor, satirlar, idx)
        if islendi:
            idx = yeni_idx
            continue
        m_cagri = re.match(r"^([a-zA-Z_]\w*)\s*\(([^)]*)\)$", ham)
        if m_cagri:
            tamam, sonuc = _v3_cagir(motor, m_cagri.group(1), m_cagri.group(2).split(","), no)
            if tamam:
                if sonuc is not None:
                    motor.bellek.tut("sonuc", sonuc, no)
                idx += 1
                continue
        motor.calistir([satirlar[idx]])
        idx += 1

class _V4Nesne:
    def __init__(self, sinif_adi, alanlar=None):
        self.__sinif__ = sinif_adi
        self.__alanlar__ = dict(alanlar) if alanlar else {}

    def al(self, anahtar, satir_no=0):
        if anahtar in self.__alanlar__:
            return self.__alanlar__[anahtar]
        raise KaratHatasi(f"'{self.__sinif__}' nesnesinde '{anahtar}' alani bulunamadi.", satir_no)

    def ata(self, anahtar, deger):
        self.__alanlar__[anahtar] = deger

def _v4_nesne_isle(motor, satirlar, idx):
    import re
    no, s = satirlar[idx]
    ham = s.strip()

    m_sinif = re.match(r"^sinif\s+([a-zA-Z_]\w*)$", ham)
    if m_sinif:
        ad = m_sinif.group(1)
        son = motor.blok_bul(satirlar, idx)
        govde = satirlar[idx + 1 : son]
        if not hasattr(motor, "_v4_siniflar"):
            motor._v4_siniflar = {}
        motor._v4_siniflar[ad] = govde
        return True, son + 1

    m_yeni = re.match(r"^tut\s+([a-zA-Z_]\w*)\s*=\s*yeni\s+([a-zA-Z_]\w*)\s*\(([^)]*)\)$", ham)
    if m_yeni:
        deg_adi, sinif_adi, arg_str = m_yeni.group(1), m_yeni.group(2), m_yeni.group(3)
        siniflar = getattr(motor, "_v4_siniflar", {})
        if sinif_adi not in siniflar:
            raise KaratHatasi(f"Bilinmeyen sinif: '{sinif_adi}'", no)
        nesne = _V4Nesne(sinif_adi)
        yedek_nesne = getattr(motor, "_v4_aktif_nesne", None)
        motor._v4_aktif_nesne = nesne
        try:
            motor.calistir(siniflar[sinif_adi])
        finally:
            motor._v4_aktif_nesne = yedek_nesne
        if arg_str.strip():
            parcalar = [p.strip() for p in arg_str.split(",") if p.strip()]
            for i, p in enumerate(parcalar):
                if "=" in p:
                    k, v = [x.strip() for x in p.split("=", 1)]
                    nesne.ata(k, motor.degerlendir(v, no))
                else:
                    nesne.ata(f"arg{i}", motor.degerlendir(p, no))
        motor.bellek.tut(deg_adi, nesne, no)
        return True, idx + 1

    m_alan_ata = re.match(r"^([a-zA-Z_]\w*)\.([a-zA-Z_]\w*)\s*=\s*(.+)$", ham)
    if m_alan_ata and motor.bellek.var_mi(m_alan_ata.group(1)):
        hedef = motor.bellek.al(m_alan_ata.group(1), no)
        if isinstance(hedef, _V4Nesne):
            hedef.ata(m_alan_ata.group(2), motor.degerlendir(m_alan_ata.group(3), no))
            return True, idx + 1

    return False, idx

def _v5_paket_listele():
    import os
    lib_yolu = os.path.expanduser("~/.local/share/karat/lib")
    pkg_yolu = os.path.expanduser("~/.local/share/karat/packages")
    bulunan = []
    for yol in (lib_yolu, pkg_yolu):
        if os.path.isdir(yol):
            for ad in sorted(os.listdir(yol)):
                if ad.endswith(".krt"):
                    bulunan.append(ad[:-4])
    return bulunan

def _v5_proje_hazirla(hedef_klasor="."):
    import os
    for alt in ("core", "stdlib", "packages", "tools", "tests", "examples"):
        os.makedirs(os.path.join(hedef_klasor, alt), exist_ok=True)
    return hedef_klasor

def _v6_tokenlestir(kaynak):
    import re
    desen = re.compile(
        r"\s*(?:"
        r"(?P<SAYI>\d+(?:\.\d+)?)"
        r"|(?P<METIN>\"[^\"]*\"|'[^']*')"
        r"|(?P<AD>[a-zA-Z_çğıöşüÇĞİÖŞÜ]\w*)"
        r"|(?P<SEMBOL>==|!=|<=|>=|[+\-*/=(),:\[\]{}.])"
        r")"
    )
    tokenler = []
    for eslesme in desen.finditer(kaynak):
        tur = eslesme.lastgroup
        if tur:
            tokenler.append((tur, eslesme.group(tur)))
    return tokenler

def _v8_gorevleri_calistir(islevler, zaman_asimi=None):
    import threading
    import time

    baslangic = time.perf_counter()
    sonuclar = [None] * len(islevler)
    hatalar = [None] * len(islevler)
    threadler = []

    def _sarmala(i, fn):
        try:
            sonuclar[i] = fn()
        except Exception as exc:
            hatalar[i] = exc

    for idx, fn in enumerate(islevler):
        t = threading.Thread(target=_sarmala, args=(idx, fn), daemon=True)
        threadler.append(t)
        t.start()

    for t in threadler:
        t.join(timeout=zaman_asimi)

    gecen_ms = round((time.perf_counter() - baslangic) * 1000, 3)
    return {
        "tamamlanan": sum(1 for t in threadler if not t.is_alive()),
        "toplam": len(islevler),
        "sure_ms": gecen_ms,
        "sonuclar": sonuclar,
        "hatalar": [str(h) if h else None for h in hatalar],
    }

def _v9_istatistik(sayilar):
    if not sayilar:
        return {"adet": 0, "toplam": 0, "ortalama": 0.0, "varyans": 0.0}
    adet = len(sayilar)
    toplam = sum(sayilar)
    ort = toplam / adet
    varyans = sum((x - ort) ** 2 for x in sayilar) / adet
    return {
        "adet": adet,
        "toplam": toplam,
        "ortalama": round(ort, 6),
        "varyans": round(varyans, 6),
    }

def _v9_nokta_carpim(a, b):
    if len(a) != len(b):
        raise KaratHatasi("Vektor boyutlari eslesmiyor.", 0)
    return sum(float(x) * float(y) for x, y in zip(a, b))

def _v9_yapay_noron(girdiler, agirliklar, sapma=0.0):
    import math
    z = _v9_nokta_carpim(girdiler, agirliklar) + float(sapma)
    if z >= 0:
        aktivasyon = 1.0 / (1.0 + math.exp(-z))
    else:
        ez = math.exp(z)
        aktivasyon = ez / (1.0 + ez)
    return {"z": round(z, 6), "cikti": round(aktivasyon, 6)}

KARAT_SURUM = "v10.0.0-olgun"
KARAT_STANDART = "KARAT-v10"

def _v10_standart_bilgi():
    import os
    import platform
    return {
        "surum": KARAT_SURUM,
        "standart": KARAT_STANDART,
        "platform": platform.system(),
        "python": platform.python_version(),
        "kok_dizin": os.path.expanduser("~/.local/share/karat"),
    }

def _v10_butunluk_raporu(motor_modulu=None):
    import os
    kok = os.path.expanduser("~/.local/share/karat")
    lib_dizin = os.path.join(kok, "lib")
    kutuphaneler = sorted(
        f[:-4] for f in os.listdir(lib_dizin) if os.path.isdir(lib_dizin) and f.endswith(".krt")
    )
    gereken_kancalar = [
        "_v3_satir_isle",
        "_v3_cagir",
        "_v3_calistir_sarmal",
        "_v4_nesne_isle",
        "_v5_paket_listele",
        "_v6_tokenlestir",
        "_v8_gorevleri_calistir",
        "_v9_istatistik",
    ]
    eksik_kancalar = []
    if motor_modulu is not None:
        eksik_kancalar = [k for k in gereken_kancalar if not hasattr(motor_modulu, k)]

    return {
        "standart": KARAT_STANDART,
        "kutuphane_sayisi": len(kutuphaneler),
        "kutuphaneler": kutuphaneler,
        "eksik_kancalar": eksik_kancalar,
        "tamam_mi": len(eksik_kancalar) == 0,
    }

def _v3_cagir(hedef, *args, **kwargs):
    if callable(hedef):
        return hedef(*args, **kwargs)
    raise KaratHatasi("Cagrilabilir nesne degil.")

// Per-country look for AI Travel Planner: accent colour, tinted background, a traditional pattern, an illustrated
// scene (landscape + landmark) in light and dark, and a "postcard" with the name in the local language and a greeting.
// Data per country: flag colours | scene | landmark | pattern | language | greeting
var __CT_DATA = `
AD|#10069F #FEDD00 #D50032|alps|belltower|diamonds|ca|Bon dia
AE|#00732F #EF3340 #1B1B1B|desert|skyline|zellige|ar|مرحبا
AF|#009A44 #D32011 #1B1B1B|alps|minaret|chevron|fa|سلام
AG|#CE1126 #0072C6 #FCD116|tropic|palms|sunburst|en|Hello
AI|#00247D #F7A21B #CF142B|tropic|lighthouse|waves|en|Hello
AL|#E41E20 #1B1B1B #8A6D3B|alps|fort|diamonds|sq|Përshëndetje
AM|#D90012 #0033A0 #F2A800|volcano|church|triangles|hy|Բարեւ
AO|#CC092F #1B1B1B #FFCB00|savanna|baobab|mudcloth|pt|Olá
AR|#2E7FC1 #F6B40E #3D3D3D|alps|obelisk|chevron|es|¡Hola!
AS|#002B7F #BF0A30 #F0C000|tropic|palms|waves|sm|Talofa
AT|#C8102E #E8E2D6 #3B3B3B|alps|cathedral|diamonds|de|Grüß Gott
AU|#012169 #E4002B #C1440E|rock|kangaroo|dots|en|G'day
AW|#418FDE #F9E814 #C8102E|tropic|lighthouse|stars|pap|Bon dia
AZ|#00B5E2 #EF3340 #509E2F|coast|skyline|ikat|az|Salam
BA|#002395 #FECB00 #5C5C5C|hills|archbridge|diamonds|bs|Zdravo
BB|#00267F #FFC726 #1B1B1B|tropic|palms|scales|en|Hello
BD|#006A4E #F42A41 #F4C430|jungle|mosque|lotus|bn|স্বাগতম
BE|#C8102E #FDDA24 #1B1B1B|plain|rowhouses|diamonds|fr|Bonjour · Hallo
BF|#EF2B2D #009E49 #FCD116|savanna|mudmosque|mudcloth|fr|Bonjour
BG|#00966E #D62612 #C9A227|alps|onion|diamonds|bg|Здравейте
BH|#CE1126 #E8E2D6 #8A1538|desert|fort|zellige|ar|مرحبا
BI|#CE1126 #1EB53A #E8D5A8|hills|hut|mudcloth|rn|Amahoro
BJ|#008751 #FCD116 #E8112D|lakes|huts|kente|fr|Bonjour
BM|#CF142B #00247D #E8C88C|coast|lighthouse|scales|en|Hello
BN|#C9A200 #1B1B1B #CF1126|jungle|mosque|kawung|ms|Selamat datang
BO|#D52B1E #F9E300 #007934|mesa|church|diamonds|es|¡Hola!
BQ|#012A87 #F9D90F #DC171D|tropic|lighthouse|scales|pap|Bon dia
BR|#009C3B #FFDF00 #002776|bay|palms|waves|pt|Oi
BS|#00778B #FFC72C #1B1B1B|tropic|dhow|scales|en|Hello
BT|#FF4E12 #FFD520 #8A2B0E|alps|fort|lotus|dz|Kuzuzangpo la
BW|#3E7CB1 #1B1B1B #C9A86A|savanna|elephant|mudcloth|tn|Dumela
BY|#C8313E #4AA657 #E8E2D6|plain|castle|diamonds|be|Прывітанне
BZ|#003F87 #CE1126 #2E8B57|jungle|mayan|waves|en|Hello
CA|#D80621 #E8E2D6 #2F5233|lakes|moose|leaf|en|Hello · Bonjour
CD|#007FFF #F7D618 #CE1021|jungle|hut|mudcloth|fr|Mbote
CF|#003082 #289728 #FFCE00|savanna|hut|stars|fr|Balao
CG|#009543 #FBDE4A #DC241F|jungle|hut|triangles|fr|Mbote
CH|#DA291C #E8E2D6 #3E5C76|alps|chalet|crosses|de|Grüezi
CI|#F77F00 #009E60 #6B4E2E|coast|cathedral|kente|fr|Bonjour
CK|#00247D #CF142B #3FA9F5|tropic|huts|stars|rar|Kia orana
CL|#0039A6 #D52B1E #6E7B8B|alps|moai|chevron|es|¡Hola!
CM|#007A5E #CE1126 #FCD116|volcano|hut|kente|fr|Bonjour
CN|#DE2910 #FFDE00 #4A3B2A|hills|wall|clouds|zh|你好
CO|#003893 #FCD116 #CE1126|hills|church|triangles|es|¡Hola!
CR|#002B7F #CE1126 #2E8B57|volcano|palms|sunburst|es|¡Pura vida!
CU|#002A8F #CF142B #2E8B57|coast|car|stripes|es|¡Hola!
CV|#003893 #CF2027 #F7D116|volcano|lighthouse|scales|pt|Olá
CW|#002B7F #F9E814 #E3A33B|coast|rowhouses|stars|pap|Bon bini
CY|#D57800 #4E5B31 #2F4F8F|coast|temple|scales|el|Γεια σας
CZ|#11457E #D7141A #E8E2D6|hills|cathedral|hexagons|cs|Dobrý den
DE|#DD0000 #FFCE00 #1B1B1B|hills|gate|timber|de|Guten Tag
DJ|#6AB2E7 #12AD2B #D7141A|desert|camel|waves|fr|Bonjour
DK|#C8102E #E8E2D6 #2E4A62|coast|rowhouses|crosses|da|Hej
DM|#006B3F #FCD116 #D41C30|volcano|palms|leaf|en|Hello
DO|#002D62 #CE1126 #2E8B57|coast|church|scales|es|¡Hola!
DZ|#006233 #D21034 #E8D5B0|mesa|fort|zellige|ar|Azul · مرحبا
EC|#0072CE #FFD100 #EF3340|volcano|church|ikat|es|¡Hola!
EE|#0072CE #1B1B1B #E8E2D6|hills|castle|stars|et|Tere
EG|#CE1126 #1B1B1B #C09300|desert|pyramids|lotus|ar|أهلاً
ER|#4189DD #12AD2B #EA0437|coast|camel|waves|ti|ሰላም
ES|#AA151B #F1BF00 #3B3B3B|hills|castle|zellige|es|¡Hola!
ET|#078930 #FCDD09 #DA121A|alps|church|triangles|am|ሰላም
FI|#002F6C #E8E2D6 #4A6B3A|lakes|cabin|crosses|fi|Hei
FJ|#2E8FC9 #CF142B #002868|tropic|huts|triangles|fj|Bula
FK|#012169 #C8102E #6E8B3D|coast|penguin|waves|en|Hello
FM|#2E8FC9 #E8E2D6 #2E5E3A|tropic|palms|stars|en|Kaselehlie
FO|#0065BD #EF303B #3E6B48|fjord|cabin|crosses|fo|Góðan dag
FR|#002654 #ED2939 #C9A227|hills|eiffel|stripes|fr|Bonjour
GA|#009E60 #FCD116 #3A75C4|coast|hut|mudcloth|fr|Bonjour
GB|#012169 #C8102E #3B3B3B|hills|bigben|tartan|en|Hello
GD|#CE1126 #007A5E #FCD116|tropic|palms|dots|en|Hello
GE|#DA291C #E8E2D6 #5C3A21|alps|church|crosses|ka|გამარჯობა
GF|#0055A4 #EF4135 #2E8B57|jungle|hut|waves|fr|Bonjour
GH|#006B3F #FCD116 #CE1126|coast|fort|kente|en|Akwaaba
GI|#DA000C #3B3B3B #8C8C8C|rock|lighthouse|waves|en|Hello
GL|#C8102E #E8E2D6 #2F5E8C|ice|rowhouses|triangles|kl|Aluu
GM|#CE1126 #0C1C8C #3A7728|lakes|acacia|kente|en|Hello
GN|#CE1126 #FCD116 #009460|lakes|hut|mudcloth|fr|Bonjour
GP|#0055A4 #F7D618 #2E8B57|tropic|lighthouse|tartan|fr|Bonjour
GQ|#3E9A00 #E32118 #0073CE|jungle|palms|triangles|es|¡Hola!
GR|#0D5EAF #E8E2D6 #D4A017|coast|chapel|meander|el|Γεια σας
GT|#2E7FC1 #E8E2D6 #2E8B57|volcano|mayan|ikat|es|¡Hola!
GU|#002868 #C8102E #3E8E41|tropic|latte|waves|ch|Håfa adai
GW|#CE1126 #FCD116 #009E49|coast|hut|kente|pt|Olá
GY|#009E49 #FCD116 #CE1126|falls|cathedral|waves|en|Hello
HK|#DE2910 #E8E2D6 #3B3B3B|city|junk|scales|zh-Hant|你好
HN|#0073CF #E8E2D6 #2E8B57|jungle|mayan|triangles|es|¡Hola!
HR|#E00000 #171796 #D4A017|coast|fort|checker|hr|Bok
HT|#00209F #D21034 #2E8B57|hills|fort|triangles|ht|Bonjou
HU|#CE2939 #477050 #C9A227|lakes|cathedral|flowers|hu|Szia
ID|#CE1126 #E8E2D6 #3B5E2B|terraces|stupa|kawung|id|Halo
IE|#169B62 #FF883E #6B8E23|hills|tower|clover|ga|Dia duit
IL|#0038B8 #E8E2D6 #C9A227|desert|fort|scales|he|שלום
IN|#E07B00 #138808 #000080|plain|taj|lotus|hi|नमस्ते
IQ|#CE1126 #007A3D #1B1B1B|desert|spiral|zellige|ar|مرحبا
IR|#239F40 #DA0000 #C9A227|desert|mosque|zellige|fa|سلام
IS|#02529C #DC1E35 #7A9E9F|ice|cabin|triangles|is|Halló
IT|#009246 #CE2B37 #C9A227|hills|colosseum|azulejo|it|Ciao
JM|#009B3A #FED100 #1B1B1B|tropic|palms|diamonds|en|Wah gwaan
JO|#CE1126 #007A3D #1B1B1B|mesa|petra|triangles|ar|أهلاً
JP|#BC002D #E8E2D6 #3B3B3B|volcano|torii|seigaiha|ja|こんにちは
KE|#006600 #BB0000 #1B1B1B|savanna|giraffe|tartan|sw|Jambo
KG|#E8112D #FFEF00 #4A3B2A|alps|ger|diamonds|ky|Салам
KH|#032EA1 #E00025 #C9A227|jungle|angkor|lotus|km|សួស្តី
KI|#CE1126 #003F87 #FCD116|tropic|huts|chevron|gil|Mauri
KM|#3A75C4 #3D8E33 #FFC61E|volcano|dhow|stars|fr|Bonjour
KN|#009E49 #CE1126 #FCD116|volcano|fort|waves|en|Hello
KP|#024FA2 #ED1C27 #C9A227|alps|arch|stars|ko|안녕하세요
KR|#CD2E3A #0047A0 #1B1B1B|hills|hanok|lattice|ko|안녕하세요
KW|#007A3D #CE1126 #1B1B1B|desert|skyline|triangles|ar|مرحبا
KY|#00247D #CF142B #3E8E41|tropic|dhow|hexagons|en|Hello
KZ|#0094B0 #FEC50C #8A5A2B|steppe|horse|chevron|kk|Сәлеметсіз бе
LA|#CE1126 #002868 #C9A227|jungle|stupa|diamonds|lo|ສະບາຍດີ
LB|#ED1C24 #00A651 #8B5A2B|hills|cedar|scales|ar|Marhaba
LC|#0077B6 #FCD116 #1B1B1B|volcano|palms|waves|en|Bonjou
LI|#002B7F #CE1126 #C9A227|alps|castle|crosses|de|Grüezi
LK|#8D153A #FFBE29 #00534E|jungle|elephant|lotus|si|ආයුබෝවන්
LR|#BF0A30 #002868 #2E8B57|coast|palms|stars|en|Hello
LS|#00209F #009543 #1B1B1B|alps|hut|triangles|st|Lumela
LT|#006A44 #FDB913 #C1272D|lakes|castle|diamonds|lt|Labas
LU|#00A1DE #EF3340 #3B3B3B|hills|fort|hexagons|lb|Moien
LV|#9E3039 #E8E2D6 #4A4A4A|coast|cathedral|stars|lv|Sveiki
LY|#E70013 #239E46 #1B1B1B|desert|arch|zellige|ar|مرحبا
MA|#C1272D #006233 #D4A017|desert|minaret|zellige|ar|Salam
MC|#CE1126 #E8E2D6 #2F5E8C|coast|skyline|scales|fr|Bonjour
MD|#0046AE #FFD200 #CC092F|hills|church|diamonds|ro|Bună
ME|#C40308 #D3AE3B #1B1B1B|fjord|fort|triangles|sr-Latn|Zdravo
MG|#FC3D32 #007E3A #C9A227|savanna|baobab|chevron|mg|Manao ahoana
MH|#003893 #DD7500 #3FA9F5|tropic|dhow|stars|mh|Iakwe
MK|#D20000 #FFE600 #3B3B3B|lakes|church|sunburst|mk|Здраво
ML|#14B53A #FCD116 #CE1126|desert|mudmosque|mudcloth|fr|I ni ce
MM|#B8860B #34B233 #EA2839|plain|stupa|lotus|my|မင်္ဂလာပါ
MN|#C4272F #015197 #F9CF02|steppe|ger|meander|mn|Сайн байна уу
MO|#00785E #E8E2D6 #C9A227|coast|cathedral|azulejo|zh-Hant|你好 · Olá
MP|#0071BC #E8E2D6 #3E8E41|tropic|latte|stars|ch|Håfa adai
MQ|#00A651 #D21034 #1B1B1B|volcano|palms|tartan|fr|Bonjour
MR|#00A95C #FFD700 #D01C1F|desert|camel|triangles|ar|مرحبا
MS|#00247D #CF142B #3E8E41|volcano|palms|clover|en|Hello
MT|#CF142B #E8E2D6 #C9A227|coast|fort|crosses|mt|Bonġu
MU|#EA2839 #1A206D #FFD500|coast|lighthouse|stripes|fr|Bonzour
MV|#D21034 #007E3A #3FA9F5|tropic|huts|waves|dv|Assalaamu alaikum
MW|#CE1126 #339E35 #1B1B1B|lakes|hut|sunburst|ny|Moni
MX|#006847 #CE1126 #C9A227|mesa|mayan|flowers|es|¡Hola!
MY|#010066 #CC0001 #FFCC00|jungle|skyline|kawung|ms|Selamat datang
MZ|#007168 #FCE100 #D21034|coast|dhow|chevron|pt|Olá
NA|#003580 #D21034 #009543|desert|acacia|dots|en|Hallo
NC|#0035AD #E31E24 #1EB53A|tropic|hut|waves|fr|Bonjour
NE|#E05206 #0DB02B #C9A227|desert|camel|dots|fr|Bonjour
NF|#007A3D #E8E2D6 #8B5A2B|coast|pines|leaf|en|Hello
NG|#008751 #E8E2D6 #6B8E23|rock|acacia|dots|en|Hello
NI|#0067C6 #E8E2D6 #2E8B57|volcano|church|waves|es|¡Hola!
NL|#AE1C28 #21468B #FF7F00|plain|windmill|azulejo|nl|Hallo
NO|#BA0C2F #00205B #3E6B48|fjord|stave|stars|nb|Hei
NP|#DC143C #003893 #8B5A2B|alps|pagoda|triangles|ne|नमस्ते
NR|#002B7F #FFC61E #3FA9F5|coast|palms|waves|en|Hello
NU|#012169 #FCD116 #C8102E|coast|huts|stars|niu|Fakaalofa lahi atu
NZ|#00247D #CC142B #2E7D32|fjord|lighthouse|waves|mi|Kia ora
OM|#DB161B #008000 #C9A227|mesa|fort|triangles|ar|مرحبا
PA|#005293 #D21034 #2E8B57|coast|skyline|stripes|es|¡Hola!
PE|#D91023 #E8E2D6 #8B5A2B|terraces|llama|chevron|es|¡Hola!
PF|#CE1126 #E8E2D6 #3FA9F5|tropic|huts|flowers|fr|Ia ora na
PG|#CE1126 #1B1B1B #FCD116|jungle|hut|diamonds|tpi|Gude
PH|#0038A8 #CE1126 #FCD116|terraces|palms|sunburst|fil|Mabuhay
PK|#01411C #E8E2D6 #C9A227|alps|mosque|lattice|ur|السلام علیکم
PL|#DC143C #E8E2D6 #2E4A62|hills|castle|flowers|pl|Dzień dobry
PM|#003F87 #F7D116 #D52B1E|coast|lighthouse|waves|fr|Bonjour
PR|#ED0000 #0050F0 #2E8B57|coast|fort|waves|es|¡Hola!
PS|#149954 #E4312B #1B1B1B|hills|olive|diamonds|ar|مرحبا
PT|#006600 #FF0000 #FFCC00|coast|tower|azulejo|pt|Olá
PW|#2E8FC9 #FFDE00 #2E8B57|karst|palms|waves|pau|Alii
PY|#D52B1E #0038A8 #2E8B57|plain|church|sunburst|es|Mba'éichapa
QA|#8A1538 #E8E2D6 #C9A227|city|dhow|triangles|ar|مرحبا
RE|#0055A4 #EF4135 #2E8B57|volcano|palms|scales|fr|Bonjour
RO|#002B7F #FCD116 #CE1126|alps|castle|diamonds|ro|Bună
RS|#C6363C #0C4076 #C9A227|hills|fort|diamonds|sr|Здраво
RU|#0039A6 #D52B1E #C9A227|plain|onion|flowers|ru|Здравствуйте
RW|#00A1DE #20603D #FAD201|hills|hut|triangles|rw|Muraho
SA|#006C35 #E8E2D6 #C9A227|desert|fort|triangles|ar|مرحبا
SB|#0051BA #215B33 #FCD116|tropic|huts|diamonds|en|Halo
SC|#003F87 #FCD856 #D62828|bay|palms|sunburst|fr|Bonzour
SD|#D21034 #007229 #1B1B1B|desert|pyramids|triangles|ar|مرحبا
SE|#006AA7 #FECC00 #C1272D|lakes|cabin|leaf|sv|Hej
SG|#EF3340 #E8E2D6 #2E8B57|city|skyline|hexagons|en|Hello · 你好 · Selamat
SH|#012169 #C8102E #3E8E41|coast|fort|stars|en|Hello
SI|#005DA4 #ED1C24 #2E8B57|lakes|church|stars|sl|Živjo
SK|#0B4EA2 #EE1C25 #3E6B48|alps|castle|triangles|sk|Dobrý deň
SL|#1EB53A #0072C6 #C9A227|coast|baobab|dots|en|Hello
SM|#1F7FB8 #E8E2D6 #C9A227|alps|fort|scales|it|Ciao
SN|#00853F #FDEF42 #E31B23|savanna|baobab|stripes|wo|Nanga def
SO|#4189DD #E8E2D6 #C9A227|coast|camel|stars|so|Salaam
SR|#377E3F #B40A2D #ECC81D|jungle|church|stars|nl|Fa waka
SS|#078930 #DA121A #0F47AF|savanna|hut|chevron|en|Hello
ST|#12AD2B #FFCE00 #D21034|volcano|palms|stars|pt|Olá
SV|#0F47AF #E8E2D6 #2E8B57|volcano|church|chevron|es|¡Hola!
SX|#ED2939 #002395 #F9E300|tropic|dhow|sunburst|en|Hello
SY|#CE1126 #007A3D #1B1B1B|desert|arch|flowers|ar|مرحبا
SZ|#3E5EB9 #FFD900 #B10C0C|hills|hut|chevron|ss|Sawubona
TC|#012169 #C8102E #F0C000|coast|lighthouse|triangles|en|Hello
TD|#002664 #FECB00 #C60C30|mesa|acacia|mudcloth|fr|Bonjour
TG|#006A4E #FFCE00 #D21034|savanna|hut|kente|fr|Bonjour
TH|#A51931 #2D2A4A #C9A227|jungle|wat|scales|th|สวัสดี
TJ|#CC0000 #006600 #F8C300|alps|fort|ikat|tg|Салом
TL|#DC241F #FFC726 #1B1B1B|coast|hut|diamonds|tet|Bondia
TM|#00843D #D22630 #C9A227|desert|horse|gul|tk|Salam
TN|#E70013 #E8E2D6 #1D5FA8|coast|chapel|azulejo|ar|Aslema
TO|#C10000 #E8E2D6 #3E8E41|tropic|palms|triangles|to|Mālō e lelei
TR|#E30A17 #E8E2D6 #1D5FA8|mesa|balloons|flowers|tr|Merhaba
TT|#CE1126 #1B1B1B #C9A227|tropic|lighthouse|stripes|en|Hello
TV|#012169 #FFCE00 #3FA9F5|tropic|palms|hexagons|tvl|Tālofa
TW|#E00000 #000095 #2E8B57|hills|lanterns|clouds|zh-Hant|你好
TZ|#1EB53A #00A3DD #FCD116|volcano|acacia|dots|sw|Karibu
UA|#0057B7 #FFD700 #3E6B48|plain|church|crosses|uk|Привіт
UG|#D90000 #FCDC04 #1B1B1B|lakes|hut|chevron|en|Oli otya
US|#B22234 #3C3B6E #C9A227|coast|liberty|stars|en|Hello
UY|#0038A8 #FCD116 #2E8B57|coast|lighthouse|sunburst|es|¡Hola!
UZ|#0099B5 #1EB53A #CE1126|desert|mosque|ikat|uz|Assalomu alaykum
VA|#B8860B #7A1F2B #3B3B3B|hills|cathedral|scales|it|Salve
VC|#002674 #FCD116 #009E60|volcano|palms|triangles|en|Hello
VE|#003893 #FCE300 #CF142B|mesa|palms|stars|es|¡Hola!
VG|#002868 #CF142B #3E8E41|tropic|dhow|waves|en|Hello
VI|#002868 #C9A227 #3E8E41|tropic|fort|stars|en|Hello
VN|#DA251D #FFFF00 #2E7D32|karst|junk|lattice|vi|Xin chào
VU|#D21034 #009543 #FDCE12|volcano|hut|leaf|bi|Halo
WF|#ED2939 #002395 #C9A227|tropic|church|triangles|fr|Bonjour
WS|#CE1126 #002B7F #3E8E41|tropic|hut|leaf|sm|Talofa
YE|#CE1126 #1B1B1B #C9A227|mesa|mudtowers|diamonds|ar|مرحبا
YT|#0055A4 #EF4135 #2E8B57|coast|dhow|waves|fr|Bonjour
ZA|#007749 #FFB81C #DE3831|mesa|rowhouses|chevron|zu|Sawubona
ZM|#198A00 #EF7D00 #DE2010|falls|acacia|mudcloth|en|Muli shani
ZW|#006400 #FFD200 #D40000|hills|fort|chevron|sn|Mhoro
`;
var __CT = (() => {
  const T = {};
  for (const line of __CT_DATA.trim().split('\n')) {
    const [cc, pal, scene, lm, pat, lang, hi] = line.split('|');
    T[cc] = {cc, pal: pal.split(' '), scene, lm, pat, lang, hi};
  }
  return T;
})();

// ---------- colour helpers (WCAG relative luminance)
var __C = (() => {
  const h2r = h => { h = h.replace('#', ''); return [0, 2, 4].map(i => parseInt(h.slice(i, i + 2), 16)); };
  const r2h = c => '#' + c.map(v => Math.max(0, Math.min(255, Math.round(v))).toString(16).padStart(2, '0')).join('');
  const mix = (a, b, t) => { const x = h2r(a), y = h2r(b); return r2h(x.map((v, i) => v + (y[i] - v) * t)); };
  const lum = h => { const [r, g, b] = h2r(h).map(v => { v /= 255; return v <= .03928 ? v / 12.92 : ((v + .055) / 1.055) ** 2.4; }); return .2126 * r + .7152 * g + .0722 * b; };
  const con = (a, b) => { const x = lum(a), y = lum(b); return (Math.max(x, y) + .05) / (Math.min(x, y) + .05); };
  // move a colour towards black (or white) until it reaches the contrast ratio against `bg`
  const reach = (c, bg, min, toward) => { let t = 0, out = c; while (con(out, bg) < min && t < 1) { t += .02; out = mix(c, toward, t); } return out; };
  return {mix, con, reach, lum};
})();

var __ctHash = s => { let h = 2166136261; for (const ch of s) { h ^= ch.charCodeAt(0); h = Math.imul(h, 16777619); } return h >>> 0; };
var __ctRnd = seed => () => { seed = (seed + 0x6D2B79F5) | 0; let t = Math.imul(seed ^ (seed >>> 15), 1 | seed); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };

// ---------- colours of one country (light and dark), all text pairs at least 4.5:1
var __ctColors = cc => {
  const d = __CT[cc]; if (!d) return null;
  const [c1, c2, c3] = d.pal, M = __C.mix, P = '#FBF6EF', I = '#23211E', N = '#0E1220';
  const L = {}, D = {};
  L.accent = __C.reach(c1, '#FFFFFF', 4.6, '#000000'); L.on = '#FFFFFF';
  D.accent = __C.reach(c1, '#121212', 6, '#FFFFFF'); D.on = __C.con(D.accent, '#111111') >= 4.6 ? '#111111' : '#FFFFFF';
  L.accentSoft = M('#FFFFFF', L.accent, .12); D.accentSoft = M('#121212', D.accent, .22);
  L.bg = M('#FBF9F5', c1, .045); D.bg = M('#121212', c1, .07);
  L.pat = c1; D.pat = M(c1, '#FFFFFF', .35);
  const hue = h => { const [r, g, b] = [1, 3, 5].map(i => parseInt(h.slice(i, i + 2), 16) / 255), mx = Math.max(r, g, b), mn = Math.min(r, g, b); if (mx - mn < .15) return -1; let x = mx === r ? ((g - b) / (mx - mn)) % 6 : mx === g ? (b - r) / (mx - mn) + 2 : (r - g) / (mx - mn) + 4; return (x * 60 + 360) % 360; };
  const warm = [c1, c2, c3].find(c => { const x = hue(c); return x >= 0 && (x <= 55 || x >= 340); }) || '#F2B84B';
  L.s1 = M(P, c2, .24); L.s2 = M(P, c1, .07); L.sun = warm; L.far = M(M(P, c2, .5), I, .12); L.mid = M(M(P, c3, .5), I, .28);
  L.near = M(c2, I, .5); L.ink = M(I, c2, .12); L.w = M(P, c1, .1); L.a = c1; L.b = c2; L.c = c3; L.p = '#FFFDF8'; L.cloud = '#FFFFFF'; L.star = 'transparent'; L.water = M(P, '#3F7FB8', .35);
  D.s1 = M(N, c2, .13); D.s2 = M(N, c1, .09); D.sun = M('#F4E9C8', warm, .18); D.far = M(N, c2, .3); D.mid = M('#070910', c3, .22);
  D.near = M('#05070C', c2, .14); D.ink = '#05060A'; D.w = M('#F6D98A', c1, .15); D.a = M(c1, '#FFFFFF', .15); D.b = M(c2, '#000000', .2); D.c = M(c3, '#000000', .2); D.p = '#CFC8BB'; D.cloud = M(N, '#FFFFFF', .1); D.star = '#FFFFFFB0'; D.water = M(N, '#3F7FB8', .3);
  return {L, D};
};

// ---------- patterns: one 40x40 tile each, drawn in colour `c`
var __ctPatterns = {
  seigaiha: c => `<g fill="none" stroke="${c}" stroke-width="2">${[[0, 40], [40, 40], [20, 20], [-20, 20], [60, 20], [0, 0], [40, 0]].map(([x, y]) => [18, 12, 6].map(r => `<path d="M${x - r} ${y}a${r} ${r} 0 0 1 ${2 * r} 0"/>`).join('')).join('')}</g>`,
  azulejo: c => `<g fill="none" stroke="${c}" stroke-width="2"><rect x="1" y="1" width="38" height="38"/><circle cx="20" cy="20" r="8"/><path d="M20 4l16 16-16 16L4 20z"/><path d="M1 9a8 8 0 0 0 8-8M31 1a8 8 0 0 0 8 8M39 31a8 8 0 0 0-8 8M9 39a8 8 0 0 0-8-8"/></g>`,
  meander: c => `<path fill="none" stroke="${c}" stroke-width="2.5" d="M0 36H34V6H8V28H26V14H16V22"/>`,
  zellige: c => `<g fill="none" stroke="${c}" stroke-width="2"><rect x="10" y="10" width="20" height="20"/><rect x="10" y="10" width="20" height="20" transform="rotate(45 20 20)"/><path d="M0 0l6 6M40 0l-6 6M0 40l6-6M40 40l-6-6"/></g>`,
  kente: c => `<g fill="${c}"><rect x="0" y="0" width="20" height="4"/><rect x="0" y="8" width="20" height="4"/><rect x="0" y="16" width="20" height="4"/><rect x="22" y="0" width="4" height="20"/><rect x="30" y="0" width="4" height="20"/><rect x="20" y="22" width="20" height="4"/><rect x="20" y="30" width="20" height="4"/><rect x="2" y="22" width="4" height="18"/><rect x="10" y="22" width="4" height="18"/></g>`,
  mudcloth: c => `<g fill="${c}" stroke="${c}" stroke-width="2"><path d="M4 8h12M10 2v12M24 30h12M30 24v12" /><circle cx="30" cy="8" r="2"/><circle cx="10" cy="30" r="2"/><path d="M0 20h40" stroke-dasharray="3 4"/></g>`,
  chevron: c => `<path fill="none" stroke="${c}" stroke-width="3" d="M0 14l10-10 10 10 10-10 10 10M0 34l10-10 10 10 10-10 10 10"/>`,
  tartan: c => `<g fill="${c}"><rect x="0" y="6" width="40" height="8" opacity=".55"/><rect x="6" y="0" width="8" height="40" opacity=".55"/><rect x="0" y="26" width="40" height="2"/><rect x="26" y="0" width="2" height="40"/></g>`,
  dots: c => `<g fill="${c}"><circle cx="10" cy="10" r="3"/><circle cx="30" cy="30" r="3"/><circle cx="30" cy="10" r="1.5"/><circle cx="10" cy="30" r="1.5"/></g>`,
  lotus: c => `<g fill="none" stroke="${c}" stroke-width="2"><path d="M20 30c-8-6-8-14 0-20 8 6 8 14 0 20zM20 30c-10 0-15-6-15-12 6 0 11 4 15 12zM20 30c10 0 15-6 15-12-6 0-11 4-15 12z"/></g>`,
  kawung: c => `<g fill="none" stroke="${c}" stroke-width="2"><ellipse cx="20" cy="8" rx="6" ry="9"/><ellipse cx="20" cy="32" rx="6" ry="9"/><ellipse cx="8" cy="20" rx="9" ry="6"/><ellipse cx="32" cy="20" rx="9" ry="6"/><circle cx="20" cy="20" r="2" fill="${c}"/></g>`,
  waves: c => `<path fill="none" stroke="${c}" stroke-width="2.5" d="M0 12q10-8 20 0t20 0M0 32q10-8 20 0t20 0"/>`,
  stars: c => `<g fill="${c}"><path d="M10 3l2.2 4.6 5 .7-3.6 3.5.9 5L10 14.4l-4.5 2.4.9-5L2.8 8.3l5-.7z"/><path d="M30 23l2.2 4.6 5 .7-3.6 3.5.9 5-4.5-2.4-4.5 2.4.9-5-3.6-3.5 5-.7z"/></g>`,
  crosses: c => `<g fill="${c}"><rect x="6" y="2" width="4" height="16"/><rect x="0" y="8" width="16" height="4"/><rect x="26" y="22" width="4" height="16"/><rect x="20" y="28" width="16" height="4"/></g>`,
  ikat: c => `<g fill="${c}"><path d="M20 2l10 18-10 18-10-18z" opacity=".55"/><path d="M20 10l5 10-5 10-5-10z"/><path d="M0 18h3v4H0zM37 18h3v4h-3z"/></g>`,
  diamonds: c => `<g fill="none" stroke="${c}" stroke-width="2"><path d="M20 4l12 16-12 16L8 20z"/><path d="M20 14l4 6-4 6-4-6z" fill="${c}"/></g>`,
  leaf: c => `<g fill="${c}"><path d="M20 4l3 7 5-3-1 7 6 1-5 5 4 4h-6v6l-6-5-6 5v-6H8l4-4-5-5 6-1-1-7 5 3z" opacity=".8"/></g>`,
  triangles: c => `<g fill="${c}"><path d="M0 18l10-14 10 14zM20 38l10-14 10 14z"/><path d="M20 18l10-14 10 14zM0 38l10-14 10 14z" opacity=".35"/></g>`,
  scales: c => `<g fill="none" stroke="${c}" stroke-width="2"><path d="M0 20a10 10 0 0 1 20 0a10 10 0 0 1 20 0M-10 40a10 10 0 0 1 20 0a10 10 0 0 1 20 0a10 10 0 0 1 20 0"/></g>`,
  hexagons: c => `<path fill="none" stroke="${c}" stroke-width="2" d="M10 2h20l10 18-10 18H10L0 20z"/>`,
  stripes: c => `<g fill="${c}"><rect y="4" width="40" height="5"/><rect y="24" width="40" height="5"/></g>`,
  timber: c => `<g fill="none" stroke="${c}" stroke-width="3"><rect x="2" y="2" width="36" height="36"/><path d="M2 2l36 36M38 2L2 38M20 2v36"/></g>`,
  checker: c => `<g fill="${c}"><rect width="20" height="20"/><rect x="20" y="20" width="20" height="20"/></g>`,
  clouds: c => `<path fill="none" stroke="${c}" stroke-width="2" d="M4 26c0-6 8-6 8 0 0-8 12-8 12 0 0-6 8-6 8 0M14 12c0-4 6-4 6 0s6 4 6 0"/>`,
  lattice: c => `<g fill="none" stroke="${c}" stroke-width="2"><rect x="2" y="2" width="36" height="36"/><rect x="12" y="12" width="16" height="16"/><path d="M20 2v10M20 28v10M2 20h10M28 20h10"/></g>`,
  flowers: c => `<g fill="${c}">${[0, 72, 144, 216, 288].map(a => `<ellipse cx="20" cy="12" rx="4" ry="7" transform="rotate(${a} 20 20)" opacity=".75"/>`).join('')}<circle cx="20" cy="20" r="3"/></g>`,
  sunburst: c => `<g stroke="${c}" stroke-width="2">${Array.from({length: 12}, (_, i) => `<path d="M20 20L${(20 + 18 * Math.cos(i * Math.PI / 6)).toFixed(1)} ${(20 + 18 * Math.sin(i * Math.PI / 6)).toFixed(1)}"/>`).join('')}<circle cx="20" cy="20" r="5" fill="${c}"/></g>`,
  clover: c => `<g fill="${c}"><circle cx="20" cy="13" r="5"/><circle cx="14" cy="22" r="5"/><circle cx="26" cy="22" r="5"/><rect x="19" y="24" width="2" height="10"/></g>`,
  gul: c => `<g fill="none" stroke="${c}" stroke-width="2"><path d="M14 4h12l10 10v12L26 36H14L4 26V14z"/><path d="M20 10v20M10 20h20"/></g>`,
};
var __ctTile = (name, color) => `<svg xmlns="http://www.w3.org/2000/svg" width="40" height="40" viewBox="0 0 40 40">${(__ctPatterns[name] || __ctPatterns.dots)(color)}</svg>`;
var __ctTileURI = (name, color, alpha) => 'url("data:image/svg+xml,' + encodeURIComponent(__ctTile(name, color).replace('<svg ', `<svg opacity="${alpha}" `)) + '")';

// ---------- scenes: far and middle ground of the landscape (800 x 420, ground near y=330)
var __ctScenes = {
  alps: r => `<path class="fr" d="M0 260 L90 170 L130 205 L210 120 L280 200 L350 150 L430 230 L520 130 L600 210 L680 160 L800 240 V420 H0Z"/><path class="sn" d="M190 140 L210 120 L232 145 L215 140 L205 150ZM500 152 L520 130 L542 156 L524 150 L512 160ZM660 180 L680 160 L700 182 L684 177Z"/><path class="md" d="M0 330 Q200 280 400 310 T800 300 V420 H0Z"/>`,
  hills: r => `<path class="fr" d="M0 280 Q120 200 260 250 T520 230 T800 250 V420 H0Z"/><path class="md" d="M0 335 Q160 285 330 315 T660 300 T800 310 V420 H0Z"/>`,
  coast: r => `<path class="fr" d="M0 250 Q140 210 260 240 L320 270 H0Z"/><rect class="wt" x="0" y="270" width="800" height="150"/><path class="fr" d="M560 272 Q620 236 690 262 Q740 250 800 268 V272Z"/><path class="md" d="M0 345 Q200 318 420 335 T800 330 V420 H0Z"/>`,
  desert: r => `<path class="fr" d="M0 290 Q150 230 300 280 T600 260 T800 285 V420 H0Z"/><path class="md" d="M0 340 Q120 300 260 330 Q420 360 560 320 T800 330 V420 H0Z"/>`,
  savanna: r => `<path class="fr" d="M0 300 Q260 285 500 295 T800 290 V420 H0Z"/><g class="fr">${[90, 610, 700].map(x => `<rect x="${x}" y="262" width="5" height="34"/><ellipse cx="${x + 2}" cy="262" rx="34" ry="8"/>`).join('')}</g><path class="md" d="M0 338 Q300 318 560 332 T800 326 V420 H0Z"/>`,
  jungle: r => `<path class="fr" d="M0 270 ${Array.from({length: 17}, (_, i) => `Q${i * 50 + 25} ${232 + (i % 3) * 12} ${i * 50 + 50} 262`).join(' ')} V420 H0Z"/><path class="md" d="M0 330 ${Array.from({length: 11}, (_, i) => `Q${i * 75 + 37} ${292 + (i % 2) * 16} ${i * 75 + 75} 322`).join(' ')} V420 H0Z"/>`,
  fjord: r => `<path class="fr" d="M0 140 L120 180 L170 290 H0Z"/><path class="fr" d="M800 150 L660 200 L600 290 H800Z"/><rect class="wt" x="0" y="285" width="800" height="135"/><path class="md" d="M0 350 Q220 320 400 340 T800 345 V420 H0Z"/>`,
  steppe: r => `<path class="fr" d="M0 296 Q200 270 400 288 T800 284 V420 H0Z"/><path class="md" d="M0 336 Q400 318 800 334 V420 H0Z"/>`,
  volcano: r => `<path class="fr" d="M120 330 L330 140 Q360 126 390 140 L610 330Z"/><path class="sn" d="M318 152 L330 140 Q360 126 390 140 L404 154 Q380 168 362 158 Q344 170 318 152Z"/><g class="cl"><circle cx="372" cy="108" r="14"/><circle cx="392" cy="92" r="18"/><circle cx="420" cy="80" r="14"/></g><path class="md" d="M0 338 Q200 312 420 330 T800 324 V420 H0Z"/>`,
  tropic: r => `<rect class="wt" x="0" y="268" width="800" height="152"/><path class="fr" d="M480 272 Q560 222 650 262 Q700 250 760 272Z"/><path class="md" d="M0 352 Q200 326 380 344 T800 352 V420 H0Z"/>`,
  terraces: r => `<path class="fr" d="M0 220 Q200 150 420 210 T800 200 V420 H0Z"/>${[0, 1, 2, 3, 4].map(i => `<path class="${i % 2 ? 'md' : 'fr'}" d="M0 ${250 + i * 22} Q200 ${222 + i * 22} 420 ${244 + i * 22} T800 ${238 + i * 22} V420 H0Z"/>`).join('')}`,
  mesa: r => `<path class="fr" d="M0 300 L60 300 L80 230 H200 L220 300 H460 L480 250 H560 L575 300 H800 V420 H0Z"/><path class="md" d="M0 338 Q260 320 520 334 T800 330 V420 H0Z"/>`,
  ice: r => `<path class="au" d="M0 120 Q200 60 400 110 T800 90" fill="none" stroke-width="18"/><path class="fr" d="M0 270 L110 220 L200 260 L300 210 L420 262 L540 222 L640 258 L800 230 V420 H0Z"/><path class="sn" d="M0 300 L800 292 V420 H0Z"/><path class="md" d="M0 350 Q300 334 800 348 V420 H0Z"/>`,
  lakes: r => `<path class="fr" d="M0 270 Q160 220 320 255 T640 240 T800 260 V420 H0Z"/><path class="wt" d="M80 330 Q300 296 560 318 T780 330 Q560 360 300 356 T80 330Z"/><path class="md" d="M0 360 Q200 340 400 356 T800 352 V420 H0Z"/>`,
  rock: r => `<path class="fr" d="M0 310 Q400 296 800 306 V420 H0Z"/><path class="lc" d="M180 312 Q190 246 260 238 H440 Q500 244 520 312Z"/><path class="md" d="M0 345 Q300 326 600 340 T800 336 V420 H0Z"/>`,
  plain: r => `<path class="fr" d="M0 298 Q400 280 800 296 V420 H0Z"/>${[0, 1, 2, 3, 4, 5].map(i => `<path class="${i % 2 ? 'fr' : 'md'}" d="M0 ${312 + i * 14} Q400 ${300 + i * 14} 800 ${312 + i * 14}V420H0Z"/>`).join('')}`,
  city: r => `<g class="fr">${Array.from({length: 18}, (_, i) => { const h = 70 + Math.floor(r() * 140); return `<rect x="${i * 46}" y="${300 - h}" width="38" height="${h + 10}"/>`; }).join('')}</g><rect class="wt" x="0" y="300" width="800" height="120"/><path class="md" d="M0 352 Q300 336 800 350 V420 H0Z"/>`,
  bay: r => `<rect class="wt" x="0" y="270" width="800" height="150"/><path class="fr" d="M470 272 Q480 170 540 160 Q590 170 600 272Z"/><path class="fr" d="M600 272 Q620 220 660 216 Q700 220 712 272Z"/><path class="md" d="M0 350 Q200 324 400 342 T800 348 V420 H0Z"/>`,
  falls: r => `<path class="fr" d="M0 200 H330 V330 H0Z"/><path class="fr" d="M430 210 H800 V330 H430Z"/><rect class="wt" x="330" y="204" width="100" height="130"/><g class="cl"><ellipse cx="380" cy="330" rx="90" ry="22"/></g><path class="md" d="M0 345 Q300 322 800 342 V420 H0Z"/>`,
  karst: r => `<rect class="wt" x="0" y="282" width="800" height="138"/>${[[60, 80, 190], [190, 60, 150], [330, 90, 210], [520, 70, 170], [660, 95, 200]].map(([x, w, t]) => `<path class="fr" d="M${x} 290 Q${x + 4} ${t} ${x + w / 2} ${t - 8} Q${x + w - 4} ${t} ${x + w} 290Z"/>`).join('')}<path class="md" d="M0 356 Q300 336 800 352 V420 H0Z"/>`,
};

// ---------- landmarks: drawn around x=0, ground at y=0, up is negative. Classes: k ink, w window, a/b/c flag colours, p paper
var __ctLand = {
  eiffel: () => `<path class="k" d="M-90 0 L-56 -92 L-36 -152 L-15 -242 L-6 -300 L0 -318 L6 -300 L15 -242 L36 -152 L56 -92 L90 0 H60 Q0 -78 -60 0Z"/><rect class="k" x="-62" y="-98" width="124" height="8"/><rect class="k" x="-40" y="-158" width="80" height="7"/><rect class="k" x="-18" y="-246" width="36" height="6"/>`,
  colosseum: () => `<path class="k" d="M-170 0 V-118 Q0 -146 170 -118 V-60 L140 -40 V0Z"/>${[0, 1, 2].map(r => Array.from({length: 13}, (_, i) => `<rect class="w" x="${-150 + i * 23}" y="${-34 - r * 32}" width="12" height="22" rx="6"/>`).join('')).join('')}`,
  bigben: () => `<rect class="k" x="-150" y="-74" width="128" height="74"/>${[-146, -116, -86, -56].map(x => `<path class="k" d="M${x} -74 l6 -16 l6 16z"/>`).join('')}<rect class="k" x="-22" y="-210" width="44" height="210"/><rect class="k" x="-28" y="-262" width="56" height="54"/><path class="k" d="M-26 -262 L0 -340 L26 -262Z"/><circle class="w" cx="0" cy="-236" r="15"/>`,
  liberty: () => `<path class="k" d="M-44 0 L-34 -92 H34 L44 0Z"/><path class="k" d="M-20 -92 L-14 -170 Q0 -186 14 -170 L18 -92Z"/><circle class="k" cx="0" cy="-186" r="11"/><path class="k" d="M-12 -196 l-8 -14 l10 6 l2 -16 l6 14 l6 -14 l2 16 l10 -6 l-8 14z"/><rect class="k" x="9" y="-250" width="8" height="84" transform="rotate(8 13 -166)"/><path class="a" d="M14 -270 q-10 10 2 18 q10 -8 -2 -18z"/>`,
  taj: () => `<rect class="p" x="-180" y="-20" width="360" height="20"/><rect class="p" x="-84" y="-118" width="168" height="98"/><rect class="w" x="-22" y="-98" width="44" height="64" rx="22"/><path class="p" d="M-58 -118 C-80 -180 -22 -216 0 -238 C22 -216 80 -180 58 -118Z"/><rect class="k" x="-2" y="-262" width="4" height="26"/>${[-64, 64].map(x => `<path class="p" d="M${x - 16} -118 c0 -30 32 -30 32 0z"/>`).join('')}${[-160, 160].map(x => `<rect class="p" x="${x - 6}" y="-176" width="12" height="156"/><path class="p" d="M${x - 10} -176 c0 -18 20 -18 20 0z"/>`).join('')}`,
  pyramids: () => `<path class="lc" d="M-230 0 L-90 -160 L50 0Z"/><path class="k" d="M-90 -160 L50 0 L-30 0Z" opacity=".25"/><path class="lc" d="M20 0 L120 -118 L220 0Z"/><path class="lc" d="M-300 0 L-250 -60 L-200 0Z"/>`,
  pagoda: () => `${[0, 1, 2, 3, 4].map(i => { const w = 150 - i * 24, y = -36 - i * 46; return `<rect class="k" x="${-w * .3}" y="${y}" width="${w * .6}" height="36"/><path class="a" d="M${-w / 2 - 16} ${y + 4} Q${-w / 2} ${y - 4} ${-w / 2 + 8} ${y - 12} H${w / 2 - 8} Q${w / 2} ${y - 4} ${w / 2 + 16} ${y + 4} Q0 ${y - 6} ${-w / 2 - 16} ${y + 4}Z"/>`; }).join('')}<rect class="k" x="-2" y="-290" width="4" height="40"/>`,
  gate: () => `<rect class="k" x="-120" y="-150" width="240" height="26"/><rect class="k" x="-56" y="-176" width="112" height="26"/><path class="k" d="M-30 -176 l10 -24 h40 l10 24z"/>${[-114, -78, -42, 30, 66, 102].map(x => `<rect class="k" x="${x}" y="-124" width="12" height="124"/>`).join('')}<rect class="k" x="-126" y="-8" width="252" height="8"/>`,
  windmill: () => `<path class="k" d="M-34 0 L-20 -150 H20 L34 0Z"/><path class="k" d="M-26 -150 L0 -176 L26 -150Z"/><rect class="w" x="-8" y="-40" width="16" height="40"/>${[22, 112, 202, 292].map(a => `<g transform="rotate(${a} 0 -158)"><rect class="k" x="-3" y="-292" width="6" height="134"/><rect class="p" x="3" y="-282" width="22" height="104" opacity=".85"/></g>`).join('')}`,
  mosque: () => `<rect class="k" x="-110" y="-70" width="220" height="70"/><path class="a" d="M-74 -70 C-74 -158 74 -158 74 -70Z"/><rect class="k" x="-2" y="-170" width="4" height="22"/>${[-140, 140].map(x => `<rect class="k" x="${x - 7}" y="-210" width="14" height="210"/><rect class="k" x="${x - 11}" y="-160" width="22" height="6"/><path class="a" d="M${x - 9} -210 L${x} -240 L${x + 9} -210Z"/>`).join('')}${Array.from({length: 5}, (_, i) => `<rect class="w" x="${-86 + i * 38}" y="-50" width="16" height="30" rx="8"/>`).join('')}`,
  onion: () => [[-70, 150, 22, 'a'], [0, 210, 30, 'c'], [70, 170, 24, 'b']].map(([x, h, w, cl]) => `<rect class="k" x="${x - w * .7}" y="${-h}" width="${w * 1.4}" height="${h}"/><path class="${cl}" d="M${x - w} ${-h} C${x - w * 1.5} ${-h - w * 1.1} ${x - w * .2} ${-h - w * 1.7} ${x} ${-h - w * 2.6} C${x + w * .2} ${-h - w * 1.7} ${x + w * 1.5} ${-h - w * 1.1} ${x + w} ${-h}Z"/>`).join('') + `<rect class="k" x="-110" y="-60" width="220" height="60"/>`,
  castle: () => `<path class="k" d="M-150 0 V-80 ${Array.from({length: 15}, (_, i) => `h10 v-10 h10 v10`).join(' ')} V0Z"/>${[-150, 150].map(x => `<rect class="k" x="${x - 22}" y="-140" width="44" height="140"/><path class="a" d="M${x - 28} -140 L${x} -190 L${x + 28} -140Z"/>`).join('')}<rect class="k" x="-34" y="-180" width="68" height="180"/><path class="a" d="M-40 -180 L0 -240 L40 -180Z"/><rect class="w" x="-10" y="-150" width="20" height="30" rx="10"/>`,
  temple: () => `<rect class="p" x="-160" y="-14" width="320" height="14"/>${Array.from({length: 8}, (_, i) => `<rect class="p" x="${-146 + i * 40}" y="-124" width="14" height="110"/>`).join('')}<rect class="p" x="-164" y="-142" width="328" height="18"/><path class="p" d="M-164 -142 L0 -196 L164 -142Z"/>`,
  angkor: () => `<rect class="k" x="-210" y="-40" width="420" height="40"/>${[[-150, 120, 28], [-75, 150, 32], [0, 210, 40], [75, 150, 32], [150, 120, 28]].map(([x, h, w]) => `<path class="k" d="M${x - w} -40 L${x - w * .7} ${-40 - h * .7} Q${x} ${-40 - h - 30} ${x + w * .7} ${-40 - h * .7} L${x + w} -40Z"/>`).join('')}`,
  stupa: () => `<rect class="k" x="-120" y="-24" width="240" height="24"/><rect class="k" x="-96" y="-44" width="192" height="20"/><path class="a" d="M-76 -44 C-76 -140 76 -140 76 -44Z"/><rect class="k" x="-20" y="-150" width="40" height="18"/><path class="a" d="M-16 -150 L0 -270 L16 -150Z"/>${[0, 1, 2, 3].map(i => `<rect class="k" x="${-12 + i * 2}" y="${-170 - i * 18}" width="${24 - i * 4}" height="4"/>`).join('')}`,
  skyline: () => `${[[-180, 120], [-140, 200], [-96, 160], [-56, 260], [-16, 190], [24, 300], [64, 170], [104, 230], [144, 140]].map(([x, h]) => `<rect class="k" x="${x}" y="${-h}" width="34" height="${h}"/>${Array.from({length: Math.floor(h / 28)}, (_, j) => `<rect class="w" x="${x + 8}" y="${-h + 14 + j * 28}" width="18" height="8"/>`).join('')}`).join('')}<path class="k" d="M24 -300 L41 -340 L58 -300Z"/>`,
  moai: () => [-90, 0, 90].map((x, i) => `<path class="k" d="M${x - 26} 0 V-100 Q${x - 30} -150 ${x - 6} -170 H${x + 18} Q${x + 30} -150 ${x + 24} -110 L${x + 30} -90 L${x + 22} -80 V0Z"/><rect class="w" x="${x - 18}" y="-136" width="28" height="5"/>`).join(''),
  petra: () => `<path class="lc" d="M-220 0 V-230 Q-100 -270 0 -250 Q120 -275 220 -232 V0Z"/><rect class="k" x="-90" y="-190" width="180" height="190" opacity=".35"/>${[-80, -46, 34, 68].map(x => `<rect class="lc" x="${x}" y="-120" width="12" height="120"/>`).join('')}<rect class="w" x="-18" y="-80" width="36" height="80" opacity=".9"/><path class="lc" d="M-96 -130 L0 -162 L96 -130Z"/><rect class="lc" x="-22" y="-214" width="44" height="60"/>`,
  mayan: () => `${[0, 1, 2, 3, 4].map(i => `<rect class="lc" x="${-150 + i * 26}" y="${-34 - i * 34}" width="${300 - i * 52}" height="36"/>`).join('')}<rect class="k" x="-24" y="-214" width="48" height="44"/><rect class="w" x="-9" y="-200" width="18" height="30"/><rect class="k" x="-16" y="-170" width="32" height="170" opacity=".3"/>`,
  lighthouse: () => `<path class="p" d="M-26 0 L-16 -170 H16 L26 0Z"/>${[0, 1, 2].map(i => `<path class="a" d="M${-24 + i * 3.2} ${-34 - i * 52} L${-22 + i * 3.4} ${-60 - i * 52} H${22 - i * 3.4} L${24 - i * 3.2} ${-34 - i * 52}Z"/>`).join('')}<rect class="k" x="-22" y="-180" width="44" height="10"/><rect class="w" x="-14" y="-206" width="28" height="26"/><path class="k" d="M-18 -206 L0 -226 L18 -206Z"/><rect class="p" x="26" y="-40" width="60" height="40"/><path class="a" d="M22 -40 L56 -62 L90 -40Z"/>`,
  chapel: () => `<rect class="p" x="-80" y="-80" width="120" height="80"/><rect class="p" x="40" y="-50" width="70" height="50"/><path class="b" d="M-58 -80 C-58 -130 18 -130 18 -80Z"/><rect class="k" x="-22" y="-150" width="4" height="26"/><rect class="k" x="-30" y="-142" width="20" height="4"/><rect class="b" x="-30" y="-50" width="20" height="50"/><rect class="b" x="62" y="-34" width="14" height="18"/>`,
  cathedral: () => `<rect class="k" x="-100" y="-150" width="200" height="150"/>${[-80, 80].map(x => `<rect class="k" x="${x - 22}" y="-230" width="44" height="230"/><path class="k" d="M${x - 24} -230 L${x} -310 L${x + 24} -230Z"/>`).join('')}<path class="k" d="M-60 -150 L0 -200 L60 -150Z"/><circle class="w" cx="0" cy="-118" r="22"/><rect class="w" x="-16" y="-70" width="32" height="70" rx="16"/>`,
  ger: () => [-70, 60].map((x, i) => `<path class="p" d="M${x - 60 + i * 10} 0 V-46 Q${x} ${-96 + i * 10} ${x + 60 - i * 10} -46 V0Z"/><path class="a" d="M${x - 62 + i * 10} -46 Q${x} ${-96 + i * 10} ${x + 62 - i * 10} -46" fill="none" stroke-width="6" style="stroke:var(--a)"/><rect class="b" x="${x - 9}" y="-34" width="18" height="34"/>`).join(''),
  palms: () => [[-80, 200, -8], [20, 160, 6], [110, 220, 10]].map(([x, h, lean]) => `<path class="k" d="M${x - 4} 0 Q${x + lean * 2} ${-h / 2} ${x + lean * 4 - 2} ${-h} h6 Q${x + lean * 2 + 6} ${-h / 2} ${x + 6} 0Z"/>${[-60, -20, 20, 60, 100, 140].map(a => `<path class="k" d="M${x + lean * 4} ${-h} q${(Math.cos((a - 90) * Math.PI / 180) * 40).toFixed(0)} ${(Math.sin((a - 90) * Math.PI / 180) * 30 - 10).toFixed(0)} ${(Math.cos((a - 90) * Math.PI / 180) * 70).toFixed(0)} ${(Math.sin((a - 90) * Math.PI / 180) * 40 + 14).toFixed(0)} q${(-Math.cos((a - 90) * Math.PI / 180) * 30).toFixed(0)} -12 ${(-Math.cos((a - 90) * Math.PI / 180) * 70).toFixed(0)} ${(-Math.sin((a - 90) * Math.PI / 180) * 40 - 14).toFixed(0)}z"/>`).join('')}`).join(''),
  baobab: () => `<path class="k" d="M-40 0 Q-50 -100 -30 -160 H30 Q50 -100 40 0Z"/>${[[-30, -160, -90, -200], [-10, -162, -40, -230], [10, -162, 30, -236], [30, -160, 96, -196]].map(([a, b, c, d]) => `<path class="k" d="M${a} ${b} Q${(a + c) / 2} ${b - 30} ${c} ${d} l6 6 Q${(a + c) / 2 + 8} ${b - 16} ${a + 12} ${b}Z"/><ellipse class="k" cx="${c}" cy="${d - 4}" rx="20" ry="9"/>`).join('')}`,
  obelisk: () => `<path class="p" d="M-16 0 L-11 -260 L0 -290 L11 -260 L16 0Z"/><rect class="w" x="-4" y="-240" width="8" height="12"/><rect class="k" x="-40" y="-10" width="80" height="10"/>`,
  torii: () => `<rect class="a" x="-80" y="-170" width="14" height="170"/><rect class="a" x="66" y="-170" width="14" height="170"/><path class="a" d="M-120 -172 Q0 -186 120 -172 L128 -192 Q0 -206 -128 -192Z"/><rect class="a" x="-96" y="-148" width="192" height="12"/><rect class="k" x="-6" y="-170" width="12" height="22"/>`,
  kangaroo: () => `<path class="k" d="M-130 -4 Q-80 -8 -44 -34 Q-50 -86 -8 -108 Q14 -120 26 -138 L24 -160 L32 -180 L38 -158 L46 -174 L48 -150 Q66 -146 76 -132 Q64 -124 46 -126 Q40 -108 30 -96 L52 -82 L48 -74 L26 -84 Q22 -58 10 -44 Q30 -28 34 -10 L66 -6 L66 0 L8 0 Q-6 -16 -26 -24 Q-70 -2 -130 0Z"/>`,
  elephant: () => `<path class="k" d="M-110 0 V-70 Q-112 -130 -40 -136 Q30 -140 56 -110 Q80 -126 96 -100 Q112 -70 96 -20 Q92 0 104 4 Q84 8 80 -18 Q84 -50 76 -66 Q66 -50 62 -30 V0 H40 V-40 H-50 V0 H-72 V-40 Q-90 -30 -94 0Z"/><circle class="w" cx="70" cy="-100" r="3"/>`,
  giraffe: () => `<path class="lc" d="M-60 0 V-80 Q-62 -110 -20 -112 L20 -112 Q34 -112 40 -124 L60 -230 Q64 -250 80 -252 L100 -248 Q108 -240 96 -234 L84 -228 L66 -120 Q60 -96 50 -90 V0 H38 V-70 H-30 V0 H-42 V-70 Q-50 -60 -48 0Z"/>${[[-30, -96], [0, -98], [24, -100], [52, -140], [60, -180], [70, -214]].map(([x, y]) => `<circle class="k" cx="${x}" cy="${y}" r="5" opacity=".45"/>`).join('')}`,
  penguin: () => [[-50, 1], [10, .8], [60, .9]].map(([x, s]) => `<g transform="translate(${x} 0) scale(${s})"><path class="k" d="M-22 0 Q-30 -60 -10 -96 Q0 -112 12 -96 Q30 -60 22 0Z"/><path class="p" d="M-12 -4 Q-18 -56 0 -82 Q16 -56 12 -4Z"/><path class="a" d="M8 -92 l14 4 l-14 4z"/></g>`).join(''),
  llama: () => `<path class="p" d="M-70 0 V-60 Q-72 -90 -30 -92 H30 Q42 -94 46 -110 L50 -170 Q52 -186 64 -188 L70 -204 L76 -190 Q90 -186 90 -174 Q86 -166 72 -168 L66 -100 Q62 -70 52 -64 V0 H40 V-50 H-40 V0 H-52 V-50 Q-60 -44 -58 0Z"/><rect class="a" x="-40" y="-92" width="70" height="10"/>`,
  moose: () => `<path class="k" d="M-90 0 V-70 Q-96 -120 -40 -126 H40 Q60 -128 72 -112 L100 -96 Q112 -84 100 -74 L84 -78 Q80 -64 70 -60 V0 H56 V-50 H-56 V0 H-70 V-50 Q-80 -40 -78 0Z"/><path class="k" d="M60 -122 q-20 -40 -6 -60 l8 14 l4 -24 l10 16 l6 -20 l8 22 q8 30 -14 52z"/>`,
  hut: () => [-60, 60].map((x, i) => `<rect class="lc" x="${x - 40 + i * 6}" y="-60" width="${80 - i * 12}" height="60"/><path class="b" d="M${x - 56 + i * 6} -56 L${x} ${-130 + i * 14} L${x + 56 - i * 6} -56Z"/><rect class="k" x="${x - 10}" y="-36" width="20" height="36"/>`).join(''),
  huts: () => [-110, 0, 110].map(x => `<rect class="k" x="${x - 30}" y="-36" width="4" height="36"/><rect class="k" x="${x + 26}" y="-36" width="4" height="36"/><rect class="lc" x="${x - 34}" y="-80" width="68" height="44"/><path class="b" d="M${x - 48} -76 L${x} -124 L${x + 48} -76Z"/><rect class="k" x="${x - 8}" y="-66" width="16" height="30"/>`).join('') + `<rect class="k" x="-150" y="-40" width="300" height="6"/>`,
  dhow: () => `<path class="k" d="M-130 -20 Q0 10 130 -30 L110 0 H-100Z"/><rect class="k" x="-6" y="-230" width="6" height="210"/><path class="p" d="M0 -226 Q100 -140 112 -40 L0 -40Z"/><path class="p" d="M-6 -200 Q-80 -110 -96 -48 L-6 -48Z" opacity=".85"/>`,
  junk: () => `<path class="k" d="M-140 -30 Q0 0 140 -46 L120 0 H-110Z"/>${[[-60, 160], [30, 200], [100, 130]].map(([x, h]) => `<rect class="k" x="${x}" y="${-30 - h}" width="5" height="${h}"/><path class="a" d="M${x + 5} ${-30 - h + 10} Q${x + 70} ${-30 - h / 2} ${x + 60} -40 H${x + 5}Z"/>${[1, 2, 3, 4].map(j => `<path class="k" d="M${x + 5} ${-30 - h + 10 + j * h / 5} h${50 + j * 3}" stroke-width="2" style="stroke:var(--ink)"/>`).join('')}`).join('')}`,
  minaret: () => `<rect class="lc" x="-200" y="-60" width="140" height="60"/>${Array.from({length: 7}, (_, i) => `<rect class="lc" x="${-200 + i * 20}" y="-70" width="12" height="10"/>`).join('')}<rect class="lc" x="-34" y="-260" width="68" height="260"/><rect class="w" x="-12" y="-220" width="24" height="34" rx="12"/><rect class="w" x="-12" y="-150" width="24" height="34" rx="12"/><rect class="lc" x="-18" y="-300" width="36" height="40"/><path class="a" d="M-12 -300 Q0 -330 12 -300Z"/><rect class="k" x="-2" y="-344" width="4" height="30"/>`,
  arch: () => `<path class="p" d="M-110 0 V-200 H110 V0 H44 V-90 Q0 -150 -44 -90 V0Z"/><rect class="p" x="-122" y="-226" width="244" height="26"/>${[-90, 74].map(x => `<rect class="w" x="${x}" y="-170" width="16" height="70" opacity=".7"/>`).join('')}`,
  belltower: () => `<rect class="lc" x="-40" y="-230" width="80" height="230"/>${[0, 1, 2].map(r => `<rect class="w" x="-22" y="${-210 + r * 50}" width="16" height="30" rx="8"/><rect class="w" x="6" y="${-210 + r * 50}" width="16" height="30" rx="8"/>`).join('')}<path class="k" d="M-46 -230 L0 -260 L46 -230Z"/><rect class="lc" x="40" y="-90" width="120" height="90"/><path class="k" d="M36 -90 L100 -126 L164 -90Z"/>`,
  rowhouses: () => Array.from({length: 7}, (_, i) => { const x = -210 + i * 60, h = 120 + (i % 3) * 22, cl = ['a', 'b', 'c', 'p'][i % 4]; return `<rect class="${cl}" x="${x}" y="${-h}" width="58" height="${h}"/><path class="${cl}" d="M${x} ${-h} L${x + 29} ${-h - 34} L${x + 58} ${-h}Z"/><path class="k" d="M${x} ${-h} L${x + 29} ${-h - 34} L${x + 58} ${-h}" fill="none" stroke-width="3" style="stroke:var(--ink)"/>${[0, 1, 2].map(j => `<rect class="w" x="${x + 10}" y="${-h + 20 + j * 34}" width="14" height="18"/><rect class="w" x="${x + 34}" y="${-h + 20 + j * 34}" width="14" height="18"/>`).join('')}`; }).join(''),
  mudmosque: () => `<path class="lc" d="M-200 0 V-110 H200 V0Z"/>${[-160, -60, 40, 140].map((x, i) => `<path class="lc" d="M${x - 22} -110 V-${180 + (i % 2) * 40} Q${x} -${206 + (i % 2) * 40} ${x + 22} -${180 + (i % 2) * 40} V-110Z"/>${[0, 1, 2, 3].map(j => `<rect class="k" x="${x - 30}" y="${-130 - j * 20}" width="60" height="3"/>`).join('')}`).join('')}`,
  tower: () => `<rect class="lc" x="-60" y="-120" width="120" height="120"/><rect class="lc" x="-34" y="-200" width="68" height="80"/>${Array.from({length: 6}, (_, i) => `<rect class="lc" x="${-60 + i * 22}" y="-132" width="14" height="12"/>`).join('')}<path class="a" d="M-40 -200 Q0 -240 40 -200Z"/><rect class="w" x="-14" y="-90" width="28" height="44" rx="14"/><rect class="lc" x="60" y="-60" width="120" height="60"/>`,
  spiral: () => `<path class="lc" d="M-120 0 L-60 -260 H60 L120 0Z"/>${[0, 1, 2, 3, 4].map(i => `<path class="k" d="M${-110 + i * 12} ${-40 - i * 50} L${110 - i * 12} ${-60 - i * 50}" stroke-width="5" style="stroke:var(--ink)" opacity=".5"/>`).join('')}`,
  ger2: () => '',
  angkor2: () => '',
  hanok: () => `<rect class="k" x="-120" y="-60" width="240" height="60"/>${[-90, -30, 30, 90].map(x => `<rect class="a" x="${x - 6}" y="-110" width="12" height="60"/>`).join('')}<path class="k" d="M-170 -100 Q-120 -110 -100 -130 H100 Q120 -110 170 -100 Q120 -104 0 -112 Q-120 -104 -170 -100Z"/><path class="k" d="M-120 -128 Q-90 -150 -60 -160 H60 Q90 -150 120 -128Z"/><path class="k" d="M-80 -158 Q-40 -186 0 -190 Q40 -186 80 -158Z"/>`,
  wat: () => `<rect class="p" x="-120" y="-70" width="240" height="70"/>${[0, 1, 2].map(i => { const w = 170 - i * 46, y = -70 - i * 40; return `<path class="a" d="M${-w} ${y + 10} L${-w * .5} ${y - 30} H${w * .5} L${w} ${y + 10}Z"/><path class="k" d="M${w * .5} ${y - 30} q10 -10 16 -24" fill="none" stroke-width="4" style="stroke:var(--c)"/>`; }).join('')}<path class="c" d="M-8 -190 L0 -250 L8 -190Z"/>`,
  arch2: () => '',
  horse: () => `<path class="k" d="M-90 0 l10 -60 q-10 -50 30 -58 h70 q20 -2 30 -24 l16 -40 q6 -12 16 -6 l26 18 q8 8 -2 14 l-22 -4 l-14 36 q-6 24 -24 30 l4 34 l12 60 h-12 l-16 -54 l-60 0 l-10 54 h-12 l6 -60 q-12 -6 -16 -14 q-16 26 -36 60z"/><path class="k" d="M-96 -96 q-24 30 -20 70" fill="none" stroke-width="6" style="stroke:var(--ink)"/>`,
  cedar: () => `<rect class="k" x="-10" y="-90" width="20" height="90"/>${[0, 1, 2, 3].map(i => `<path class="lb" d="M${-130 + i * 26} ${-60 - i * 38} Q0 ${-100 - i * 38} ${130 - i * 26} ${-60 - i * 38} Q0 ${-76 - i * 38} ${-130 + i * 26} ${-60 - i * 38}Z"/>`).join('')}`,
  olive: () => `<path class="k" d="M-14 0 Q-24 -40 -6 -80 Q-30 -100 -50 -96 Q-24 -112 0 -96 Q20 -112 44 -104 Q24 -96 12 -80 Q30 -40 14 0Z"/><path class="lb" d="M-100 -110 Q-90 -170 -20 -176 Q40 -200 90 -160 Q130 -130 100 -100 Q40 -84 0 -96 Q-60 -82 -100 -110Z"/>`,
  pines: () => [[-80, 1], [0, 1.3], [80, .9]].map(([x, s]) => `<g transform="translate(${x} 0) scale(${s})"><rect class="k" x="-5" y="-40" width="10" height="40"/>${[0, 1, 2, 3, 4].map(i => `<path class="lb" d="M-${50 - i * 8} ${-30 - i * 30} L0 ${-70 - i * 30} L${50 - i * 8} ${-30 - i * 30}Z"/>`).join('')}</g>`).join(''),
  acacia: () => `<path class="k" d="M-6 0 Q-10 -60 -40 -100 l6 -4 Q-10 -76 0 -60 Q10 -90 40 -110 l4 6 Q16 -84 8 -40 L6 0Z"/><path class="k" d="M-120 -104 Q-60 -140 0 -128 Q70 -144 130 -110 Q60 -96 0 -104 Q-60 -94 -120 -104Z"/>`,
  latte: () => [-80, 0, 80].map(x => `<path class="lc" d="M${x - 14} 0 L${x - 10} -110 H${x + 10} L${x + 14} 0Z"/><path class="lc" d="M${x - 34} -110 Q${x} -150 ${x + 34} -110Z"/>`).join(''),
  church: () => `<rect class="p" x="-90" y="-110" width="180" height="110"/><path class="a" d="M-100 -110 L0 -160 L100 -110Z"/><rect class="p" x="-24" y="-230" width="48" height="120"/><path class="a" d="M-28 -230 Q0 -290 28 -230Z"/><rect class="k" x="-2" y="-300" width="4" height="30"/><rect class="k" x="-10" y="-292" width="20" height="4"/><rect class="w" x="-14" y="-200" width="28" height="40" rx="14"/><rect class="k" x="-20" y="-60" width="40" height="60" rx="20"/>`,
  stave: () => `<rect class="k" x="-60" y="-80" width="120" height="80"/>${[0, 1, 2].map(i => `<path class="k" d="M${-90 + i * 24} ${-76 - i * 50} L0 ${-126 - i * 50} L${90 - i * 24} ${-76 - i * 50}Z"/><rect class="k" x="${-50 + i * 14}" y="${-120 - i * 50}" width="${100 - i * 28}" height="46"/>`).join('')}<path class="k" d="M-12 -232 L0 -300 L12 -232Z"/><path class="a" d="M-80 -76 l-16 -14 M80 -76 l16 -14" stroke-width="4" style="stroke:var(--a)"/>`,
  cabin: () => [-90, 60].map((x, i) => `<rect class="a" x="${x - 60 + i * 10}" y="-80" width="${120 - i * 20}" height="80"/><path class="k" d="M${x - 72 + i * 10} -76 L${x} ${-130 + i * 10} L${x + 72 - i * 10} -76Z"/><rect class="p" x="${x - 40 + i * 10}" y="-60" width="22" height="22"/><rect class="p" x="${x + 16 - i * 4}" y="-60" width="22" height="22"/><rect class="p" x="${x - 10}" y="-40" width="20" height="40"/>`).join(''),
  chalet: () => `<rect class="p" x="-100" y="-90" width="200" height="90"/><rect class="lc" x="-100" y="-90" width="200" height="30"/><path class="k" d="M-140 -84 L0 -170 L140 -84 L128 -78 L0 -156 L-128 -78Z"/>${[-70, -24, 22, 66].map(x => `<rect class="w" x="${x}" y="-56" width="22" height="24"/><rect class="a" x="${x - 2}" y="-30" width="26" height="8"/>`).join('')}`,
  wall: () => `<path class="k" d="M-260 -40 Q-160 -110 -60 -80 Q40 -50 140 -120 Q200 -150 260 -110 V-90 Q200 -130 140 -100 Q40 -30 -60 -60 Q-160 -90 -260 -20Z"/>${[[-160, -96], [140, -126]].map(([x, y]) => `<rect class="k" x="${x - 26}" y="${y - 50}" width="52" height="56"/><path class="a" d="M${x - 36} ${y - 50} Q${x} ${y - 70} ${x + 36} ${y - 50}Z"/>`).join('')}`,
  car: () => `<path class="a" d="M-130 -20 V-50 Q-128 -66 -100 -70 L-60 -76 Q-40 -110 0 -110 H50 Q76 -108 90 -76 L120 -70 Q136 -64 136 -46 V-20Z"/><rect class="w" x="-40" y="-102" width="36" height="24"/><rect class="w" x="6" y="-102" width="40" height="24"/>${[-80, 84].map(x => `<circle class="k" cx="${x}" cy="-18" r="20"/><circle class="p" cx="${x}" cy="-18" r="8"/>`).join('')}`,
  fort: () => `<path class="lc" d="M-220 0 V-110 ${Array.from({length: 22}, () => 'h10 v-10 h10 v10').join(' ')} V0Z"/>${[-220, 0, 220].map(x => `<rect class="lc" x="${x - 30}" y="-170" width="60" height="170"/>${[0, 1, 2].map(j => `<rect class="lc" x="${x - 30 + j * 24}" y="-182" width="12" height="12"/>`).join('')}<rect class="w" x="${x - 6}" y="-140" width="12" height="20"/>`).join('')}<rect class="k" x="-18" y="-50" width="36" height="50" rx="18"/>`,
  camel: () => [[-70, 1], [70, .85]].map(([x, sc]) => `<g transform="translate(${x} 0) scale(${sc})"><path class="k" d="M-90 0 L-84 -70 Q-98 -80 -96 -96 Q-80 -120 -50 -118 Q-28 -162 0 -124 Q20 -120 34 -112 Q50 -122 58 -150 Q64 -166 82 -162 L98 -156 Q100 -146 88 -146 L76 -144 Q72 -118 56 -96 L50 -76 L54 0 H44 L40 -64 H-60 L-64 0 H-74 L-70 -62 Q-78 -60 -80 0Z"/><path class="a" d="M-44 -118 Q-24 -150 -6 -124 Q-24 -112 -44 -118Z" opacity=".8"/></g>`).join(''),
  balloons: () => [[-120, -220, 1, 'a'], [20, -280, .8, 'b'], [120, -180, 1.1, 'c'], [-30, -140, .6, 'a']].map(([x, y, s, cl]) => `<g transform="translate(${x} ${y}) scale(${s})"><path class="${cl}" d="M-40 0 Q-46 -70 0 -76 Q46 -70 40 0 Q24 30 8 44 H-8 Q-24 30 -40 0Z"/><path class="p" d="M-14 -74 Q-20 0 -6 44 M14 -74 Q20 0 6 44" fill="none" stroke-width="3" style="stroke:var(--p)" opacity=".7"/><rect class="k" x="-9" y="52" width="18" height="14"/></g>`).join(''),
  lanterns: () => [[-150, -150, 1.2], [-40, -110, 1], [70, -175, 1.35], [160, -125, .9], [10, -64, .8]].map(([x, y, s]) => `<g transform="translate(${x} ${y}) scale(${s})"><path class="a" d="M-18 0 Q-22 -40 0 -46 Q22 -40 18 0Z"/><rect class="w" x="-10" y="-6" width="20" height="8"/></g>`).join('') + `<path class="k" d="M-240 0 Q-120 -30 0 -10 T240 -20 V0Z"/>`,
  mudtowers: () => [[-160, 200], [-110, 240], [-60, 180], [-10, 260], [40, 220], [90, 250], [140, 190]].map(([x, h]) => `<rect class="lc" x="${x}" y="${-h}" width="46" height="${h}"/>${Array.from({length: Math.floor(h / 36)}, (_, j) => `<rect class="p" x="${x + 10}" y="${-h + 18 + j * 36}" width="10" height="10"/><rect class="p" x="${x + 26}" y="${-h + 18 + j * 36}" width="10" height="10"/>`).join('')}<rect class="p" x="${x}" y="${-h}" width="46" height="8"/>`).join(''),
  archbridge: () => `<path class="lc" d="M-230 0 V-90 Q-180 -110 -140 -110 Q0 -230 140 -110 Q180 -110 230 -90 V0 H140 Q0 -120 -140 0Z"/><rect class="lc" x="-250" y="-140" width="60" height="140"/><rect class="lc" x="190" y="-150" width="60" height="150"/><path class="a" d="M-256 -140 L-220 -170 L-184 -140Z"/><path class="a" d="M184 -150 L220 -180 L256 -150Z"/>`,
};
['ger2', 'angkor2', 'arch2'].forEach(k => delete __ctLand[k]);

var __ctSize = {lighthouse: 1.35, huts: 1.3, hut: 1.4, chapel: 1.35, cabin: 1.3, ger: 1.45, penguin: 1.6, latte: 1.45, acacia: 1.35, church: 1.08, camel: 1.3, elephant: 1.3, horse: 1.3, llama: 1.25, kangaroo: 1.35, moose: 1.3, giraffe: 1.2, lanterns: 1.15, chalet: 1.3, car: 1.35, dhow: 1.2, olive: 1.35, cedar: 1.35, pines: 1.25, baobab: 1.15, tower: 1.25, wall: 1.25, eiffel: 1.12, bigben: 1.1, mosque: 1.1, stupa: 1.15, belltower: 1.15, obelisk: 1.1, torii: 1.2, mayan: 1.05, archbridge: 1.05};
var __ctSceneCount = 0;
// SVG (inner markup) of one country's scene; the CSS variables carry both themes
var __ctScene = (cc, opt) => {
  const d = __CT[cc]; if (!d) return null;
  const r = __ctRnd(__ctHash(cc)), id = 'ct' + cc + (__ctSceneCount++);
  const right = opt && opt.right;   // trip home: the title and countdown sit on the left, so keep the picture on the right
  const sx = right ? 520 + Math.floor(r() * 220) : 120 + Math.floor(r() * 560), sy = 70 + Math.floor(r() * 60), sr = 34 + Math.floor(r() * 22);
  const lx = right ? 610 + Math.floor(r() * 70) : 220 + Math.floor(r() * 360), ls = (.92 + r() * .14) * (__ctSize[d.lm] || 1) * (right ? .7 : 1), lyBase = d.scene === 'coast' || d.scene === 'tropic' || d.scene === 'bay' || d.scene === 'city' || d.scene === 'karst' || d.scene === 'fjord' ? 344 : 334;
  const clouds = Array.from({length: 2 + Math.floor(r() * 3)}, () => { const x = Math.floor(r() * 760), y = 40 + Math.floor(r() * 120), w = 40 + Math.floor(r() * 60); return `<g class="cl"><ellipse cx="${x}" cy="${y}" rx="${w}" ry="${w * .28}"/><ellipse cx="${x + w * .3}" cy="${y - w * .18}" rx="${w * .5}" ry="${w * .3}"/></g>`; }).join('');
  const stars = Array.from({length: 26}, () => `<circle class="st" cx="${Math.floor(r() * 800)}" cy="${Math.floor(r() * 200)}" r="${(r() * 1.6 + .6).toFixed(1)}"/>`).join('');
  const terrain = (__ctScenes[d.scene] || __ctScenes.hills)(r);
  const land = (__ctLand[d.lm] || __ctLand.tower)();
  const C = __ctColors(cc);
  return `<defs><linearGradient id="${id}g" x1="0" y1="0" x2="0" y2="1"><stop offset="0" style="stop-color:var(--s1)"/><stop offset="1" style="stop-color:var(--s2)"/></linearGradient><pattern id="${id}p" width="40" height="40" patternUnits="userSpaceOnUse" patternTransform="scale(.7)">${(__ctPatterns[d.pat] || __ctPatterns.dots)('var(--a)').replace(/(fill|stroke)="var\(--a\)"/g, '$1="currentColor"')}</pattern></defs>`
    + `<rect width="800" height="420" fill="url(#${id}g)"/>${stars}<circle class="sun" cx="${sx}" cy="${sy}" r="${sr}"/><circle class="sun" cx="${sx}" cy="${sy}" r="${sr + 16}" opacity=".18"/>${clouds}`
    + terrain + `<g transform="translate(${lx} ${lyBase}) scale(${ls.toFixed(2)})">${land}</g>`
    + `<path class="nr" d="M0 ${lyBase + 6} Q200 ${lyBase - 8} 400 ${lyBase + 4} T800 ${lyBase} V420 H0Z"/><path d="M0 ${lyBase + 26} Q200 ${lyBase + 14} 400 ${lyBase + 24} T800 ${lyBase + 20} V420 H0Z" fill="url(#${id}p)" style="color:var(--a)" opacity=".28"/>`;
};
var __ctVars = cc => { const C = __ctColors(cc); if (!C) return {}; const o = {}; for (const k of ['s1', 's2', 'sun', 'far', 'mid', 'near', 'ink', 'w', 'a', 'b', 'c', 'p', 'cloud', 'star', 'water']) o['--' + k] = `light-dark(${C.L[k]},${C.D[k]})`; return o; };
var __ctVarsCSS = cc => Object.entries(__ctVars(cc)).map(([k, v]) => `${k}:${v}`).join(';');

// ---------- whole-page theme
var __ctCurrent = undefined;
var __applyTheme = (cc) => {
  try {
    if (typeof document === 'undefined') return;
    cc = cc && __CT[cc] ? cc : null;
    if (cc === __ctCurrent) return;
    __ctCurrent = cc;
    const root = document.documentElement;
    let st = document.getElementById('ct-style');
    if (!cc) { root.removeAttribute('data-country'); st && (st.textContent = ''); return; }
    const C = __ctColors(cc), d = __CT[cc];
    if (!st) { st = document.createElement('style'); st.id = 'ct-style'; document.head.appendChild(st); }
    const tl = __ctTileURI(d.pat, C.L.pat, .16), td = __ctTileURI(d.pat, C.D.pat, .12);
    st.textContent = `html[data-country]{--bg:light-dark(${C.L.bg},${C.D.bg});--cA:light-dark(${C.L.accent},${C.D.accent});--cOn:light-dark(${C.L.on},${C.D.on});--cSoft:light-dark(${C.L.accentSoft},${C.D.accentSoft});--ctPat:${tl}}
@media (prefers-color-scheme:dark){html[data-country]:not([data-theme=light]){--ctPat:${td}}}
html[data-country][data-theme=dark]{--ctPat:${td}}`;
    root.setAttribute('data-country', cc);
  } catch (_) {}
};

// ---------- "postcard" shown in the questionnaire once a country is chosen
var __ctEsc = s => String(s).replace(/[&<>"']/g, c => ({'&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;'}[c]));
var __ctName = (cc, lang) => { try { return new Intl.DisplayNames([lang], {type: 'region'}).of(cc) || cc; } catch (_) { return cc; } };
var __postcard = (cc, lang) => {
  const d = __CT[cc]; if (!d) return '';
  const ui = lang === 'es' ? 'es' : 'en', here = __ctName(cc, ui === 'es' ? 'es' : 'en'), native = __ctName(cc, d.lang);
  const rtl = s => /[\u0590-\u08FF\uFB1D-\uFDFF\uFE70-\uFEFF]/.test(s);
  const line = ui === 'es' ? `Tu viaje se vestirá con los colores de ${here}.` : `Your trip is now dressed in ${here}'s colours.`;
  return `<svg class="cscene" viewBox="0 0 800 420" preserveAspectRatio="xMidYMax slice" aria-hidden="true" style="${__ctVarsCSS(cc)}">${__ctScene(cc)}</svg>`
    + `<div class="cpTxt"><p class="cpHi"><bdi lang="${__ctEsc(d.lang)}">${__ctEsc(d.hi)}</bdi></p><p class="cpName"><span lang="${__ctEsc(d.lang)}"${rtl(native) ? ' dir="rtl"' : ''}>${__ctEsc(native)}</span>${native !== here ? ` <span class="cpAlt">· ${__ctEsc(here)}</span>` : ''}</p><p class="cpLine">${__ctEsc(line)}</p></div>`;
};

// ---------- country code from a saved trip's country name ("Japón", "Italy"...)
var __ctNames = null;
var __ccFromName = name => {
  if (!name) return null;
  if (!__ctNames) { __ctNames = {}; for (const cc of Object.keys(__CT)) for (const l of ['en', 'es']) { const n = __ctName(cc, l); if (n) __ctNames[n.toLowerCase()] = cc; } }
  return __ctNames[String(name).trim().toLowerCase()] || null;
};

var __CT_CSS = `
.cscene .fr{fill:var(--far)}.cscene .md{fill:var(--mid)}.cscene .nr{fill:var(--near)}.cscene .wt{fill:var(--water)}.cscene .sn{fill:var(--p)}.cscene .cl{fill:var(--cloud)}.cscene .st{fill:var(--star)}.cscene .sun{fill:var(--sun)}.cscene .au{stroke:var(--a);opacity:.35}
.cscene .k{fill:var(--ink)}.cscene .w{fill:var(--w)}.cscene .a{fill:var(--a)}.cscene .b,.cscene .lb{fill:var(--b)}.cscene .c,.cscene .lc{fill:var(--c)}.cscene .p{fill:var(--p)}
html[data-country] body::before{content:"";position:fixed;inset:0;z-index:-1;pointer-events:none;background-image:var(--ctPat);background-size:56px 56px;-webkit-mask-image:radial-gradient(ellipse at 50% 45%,transparent 38%,#000 88%);mask-image:radial-gradient(ellipse at 50% 45%,transparent 38%,#000 88%)}
html[data-country] .btn.pri{background:var(--cA);border-color:var(--cA);color:var(--cOn)}
html[data-country] .dot{background:var(--cA)}
html[data-country] :focus-visible{outline-color:var(--cA)}
html[data-country] .qprog span{background:var(--cA)}
html[data-country] .st.on i{background:var(--cA);border-color:var(--cA);color:var(--cOn);box-shadow:0 0 0 5px var(--cSoft)}
html[data-country] .tabbar button[aria-current=page]{color:var(--cA)}
html[data-country] .spin{border-top-color:var(--cA)}
html[data-country] .act.now .body::before{background:var(--cA);border-color:var(--cA);box-shadow:0 0 0 5px var(--cSoft)}
html[data-country] .wNum{background:var(--cSoft);color:var(--cA)}
html[data-country] .tripCard.picked{border-color:var(--cA);box-shadow:inset 0 0 0 1px var(--cA)}
.cpost{position:relative;display:grid;grid-template-columns:minmax(0,220px) minmax(0,1fr);gap:0;align-items:stretch;border:1px solid var(--line);border-radius:20px;overflow:hidden;background:var(--card);margin:0 0 20px;min-height:132px}
.cpost .cscene{width:100%;height:100%;min-height:132px;display:block}
.cpTxt{padding:16px 20px;display:flex;flex-direction:column;justify-content:center;gap:2px;border-left:4px solid var(--cA,var(--red))}
.cpHi{font:900 1.5rem/1.15 "Zen Kaku Gothic New","Noto Sans",system-ui,sans-serif;margin:0;color:var(--cA,var(--red))}
.cpName{margin:0;font-weight:700;font-size:1.05rem}.cpAlt{color:var(--mut);font-weight:400}
.cpLine{margin:4px 0 0;color:var(--mut);font-size:.875rem}
.hero:has(>svg.cscene){color:var(--ink);background:var(--card);--heroScrim:light-dark(#FBF6EFD9,#0E1220D9)}
.hero:has(>svg.cscene)>svg{z-index:0}
.hero:has(>svg.cscene)::before{content:"";position:absolute;inset:0;z-index:1;pointer-events:none;background:linear-gradient(90deg,var(--heroScrim) 0,var(--heroScrim) 34%,transparent 64%)}
.hero:has(>svg.cscene) .in{z-index:2;background:none}
.hero:has(>svg.cscene) .in h1,.hero:has(>svg.cscene) .in>p{color:var(--ink)!important}.hero:has(>svg.cscene) .in>p.xs,.hero:has(>svg.cscene) .in .mut{color:var(--mut)!important}.hero:has(>svg.cscene) .cd>*{background:color-mix(in srgb,var(--card) 92%,transparent)!important;color:var(--ink)!important;border:1px solid var(--line)}.hero:has(>svg.cscene) .cd>* *{color:inherit}.hero:has(>svg.cscene) .cd>* small,.hero:has(>svg.cscene) .cd>* span{color:var(--mut)!important}
@media (max-width:700px){.hero:has(>svg.cscene)::before{background:linear-gradient(180deg,var(--heroScrim) 0,var(--heroScrim) 52%,transparent 80%)}}
@media (max-width:600px){.cpost{grid-template-columns:minmax(0,1fr)}.cpost .cscene{height:auto;min-height:0;aspect-ratio:2/1}.cpTxt{border-left:0;border-top:4px solid var(--cA,var(--red))}}
`;
var __ctInstallCSS = () => { try { if (typeof document === 'undefined' || document.getElementById('ct-base')) return; const s = document.createElement('style'); s.id = 'ct-base'; s.textContent = __CT_CSS; document.head.appendChild(s); } catch (_) {} };
__ctInstallCSS();

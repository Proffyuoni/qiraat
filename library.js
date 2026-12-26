/* The app's contents. This is the only file to edit when a Mushaf or a recitation is added.

   MUSHAFS  one entry for each Mushaf; its pages are in the folder m
            pages: number of pages · sp: page each surah starts on · jp: page each juz starts on
            scan: the beginning of its file names, for a scanned Mushaf (twenty pages in a file)
            notes: true when it has margin notes · key: what its colours mean
   READERS  the ten readers, each with two narrators
            mushaf: a name from MUSHAFS, or "" while its PDF has not been added
            audio:  a web address that ends in "/" and holds 001.mp3 to 114.mp3,
                    or the address of one .mp3 with the whole Quran, or "" while there is none
            by:     who is reciting
            swap:   surahs that play from another file, because the first one is cut short
            more:   other reciters of the same narration, each with audio, by and swap as above, and
                    times: the name of its word times (m/t-<times>.js)
                    title: set when the files are named "001 - الفاتحة.mp3"; holds the names spelled another way */
const MADINA={
 pages:604,
 sp:[1,2,50,77,106,128,151,177,187,208,221,235,249,255,262,267,282,293,305,312,322,332,342,350,359,367,377,385,396,404,411,415,418,428,434,440,446,453,458,467,477,483,489,496,499,502,507,511,515,518,520,523,526,528,531,534,537,542,545,549,551,553,554,556,558,560,562,564,566,568,570,572,574,575,577,578,580,582,583,585,586,587,587,589,590,591,591,592,593,594,595,595,596,596,597,597,598,598,599,599,600,600,601,601,601,602,602,602,603,603,603,604,604,604],
 jp:[1,22,42,62,82,102,121,142,162,182,201,222,242,262,282,302,322,342,362,382,402,422,442,462,482,502,522,542,562,582]
};
const NAFI={
 pages:559,
 sp:[1,2,43,66,92,111,131,154,163,180,192,205,217,223,229,234,247,258,269,276,286,294,304,312,321,328,338,346,356,364,370,373,376,385,391,397,402,409,414,422,431,436,442,448,451,455,459,463,468,470,473,476,479,481,484,487,490,495,498,501,504,506,507,508,510,512,514,517,519,521,523,525,527,528,530,532,534,535,537,538,540,540,541,543,544,545,545,546,547,548,549,549,550,551,551,552,552,553,554,554,555,555,555,556,556,557,557,557,558,558,558,559,559,559],
 jp:[1,20,37,54,71,88,106,124,141,159,175,193,212,229,247,266,286,304,324,343,362,380,399,418,436,455,475,495,515,536]
};
/* the colour keys printed in the PDFs */
const C={hafs:['#f0f','الحرف المخالف لحفص'],idgham:['#00f','الإدغام'],imala:['#f00','الإمالة'],sila:['#f00','صلة ميم الجمع'],ha:['#00f','هاء الضمير'],sakt:['#0cf','السكت'],ghunna:['#0cf','الغنة مع الخاء والغين'],ishmam:['#ff6500','إشمام الصاد صوت الزاي'],taqlil:['','التقليل']};
const MUSHAFS={
 qalun:{...NAFI,scan:'qalun'},
 warsh:{...NAFI,scan:'warsh'},
 bazzi:{...MADINA,key:[C.hafs,C.ha,C.sila]},
 qunbul:{...MADINA,key:[C.hafs,C.ha,C.sila]},
 'duri-abu-amr':{...MADINA,key:[C.hafs,C.idgham,C.imala,C.taqlil]},
 susi:{...MADINA,key:[C.hafs,C.idgham,C.imala,C.taqlil]},
 hisham:{...MADINA,sp:[1,2,50,77,106,128,151,177,187,208,221,235,249,255,262,267,282,293,305,312,322,332,342,350,359,367,377,385,396,404,411,415,418,428,434,440,446,453,458,467,477,483,489,496,499,502,507,511,515,518,520,523,526,528,531,534,537,542,545,549,551,553,554,556,558,560,562,564,566,568,570,572,574,575,577,578,580,582,583,585,586,587,587,589,590,591,591,592,593,594,594,595,596,596,597,597,598,598,599,599,600,600,601,601,601,602,602,602,603,603,603,604,604,604],key:[C.hafs,C.idgham,C.imala]},
 'ibn-dhakwan':{...MADINA,sp:[1,2,50,77,106,128,151,177,187,208,221,235,249,255,262,267,282,293,305,312,322,332,342,350,359,367,377,385,396,404,411,415,418,428,434,440,446,453,458,467,477,483,489,496,499,502,507,511,515,518,520,523,526,528,531,534,537,542,545,549,551,553,554,556,558,560,562,564,566,568,570,572,574,575,577,578,580,582,583,585,586,587,587,589,590,591,591,592,593,594,595,595,596,596,597,597,598,598,599,599,600,600,600,601,601,602,602,602,603,603,603,604,604,604],key:[C.hafs,C.idgham,C.imala]},
 shuba:{...MADINA,scan:'hafs',notes:true,key:[['#0a8a3a','موضع يخالف فيه شعبة حفصًا، وروايته في الهامش']]},
 hafs:{...MADINA,scan:'hafs',key:[['#0a8a3a','موضع يخالف فيه شعبة حفصًا']]},
 khalaf:{...MADINA,key:[C.hafs,C.idgham,C.imala,C.sakt,C.ishmam]},
 khallad:{...MADINA,sp:[1,2,50,77,106,128,151,177,187,208,221,235,249,255,262,267,282,293,305,312,322,332,342,350,359,367,377,385,396,404,411,415,418,428,434,440,446,453,458,467,477,483,489,496,499,502,507,511,515,518,520,523,526,528,531,534,537,542,545,549,551,553,554,556,558,560,562,564,566,568,570,572,574,575,577,578,580,582,583,585,586,587,587,589,590,591,591,592,593,594,594,595,596,596,597,597,598,598,599,599,600,600,601,601,601,602,602,602,603,603,603,604,604,604],key:[C.hafs,C.idgham,C.imala,C.sakt,C.ishmam]},
 'abu-harith':{...MADINA,key:[C.hafs,C.idgham,C.imala,C.ishmam]},
 'duri-kisai':{...MADINA,key:[C.hafs,C.idgham,C.imala,C.ishmam]},
 'ibn-wardan':{...MADINA,key:[C.hafs,C.sila,C.ghunna,C.idgham]},
 'ibn-jammaz':{...MADINA,key:[C.hafs,C.sila,C.ghunna,C.idgham]},
 ruways:{...MADINA,key:[C.hafs,C.imala,C.idgham]},
 rawh:{...MADINA,key:[C.hafs,C.idgham]},
 ishaq:{...MADINA,key:[C.hafs,C.idgham,C.imala]},
 idris:{...MADINA,key:[C.hafs,C.idgham,C.imala]}
};
const Q3='https://cdn.mp3quran.net/audio/';
const IA='https://archive.org/download/';
/* Mishary Al-Afasy: the narrations that he has recorded in full */
const AFASY='مشاري راشد العفاسي',SPELL={82:'الإنفطار',84:'الإنشقاق'};
const AFASY_KHALAF={times:'khalaf-ashir-afasy',audio:IA+'alafasy-2024/',by:AFASY};
/* his newer Shu'ba recording stops at surah 77; the older one has the rest (its files 108 and 109 are named the wrong way round) */
const AFASY_SHUBA=Object.fromEntries(['النبأ','النازعات','عبس','التكوير','الانفطار','المطففين','الانشقاق','البروج','الطارق','الأعلى','الغاشية','الفجر','البلد','الشمس','الليل','الضحى','الشرح','التين','العلق','القدر','البينة','الزلزلة','العاديات','القارعة','التكاثر','العصر','الهمزة','الفيل','قريش','الماعون','الكوثر','الكافرون','النصر','المسد','الإخلاص','الفلق','الناس'].map((n,i)=>[({108:109,109:108})[78+i]||78+i,{audio:IA+'s1106dddddddddd/'+encodeURIComponent(String(78+i).padStart(3,'0')+' - '+n+'.mp3')}]));
const READERS=[
 {name:'نافع المدني',of:'عن نافع',n:[
  {id:'qalun',name:'قالون',mushaf:'qalun',audio:Q3+'mahmoud-husary/r5/',by:'محمود خليل الحصري'},
  {id:'warsh',name:'ورش',mushaf:'warsh',audio:Q3+'mahmoud-husary/r3/',by:'محمود خليل الحصري'}]},
 {name:'ابن كثير المكي',of:'عن ابن كثير',n:[
  {id:'bazzi',name:'البزي',mushaf:'bazzi',audio:Q3+'ahmad-deeban/r4/',by:'أحمد ديبان'},
  {id:'qunbul',name:'قنبل',mushaf:'qunbul',audio:Q3+'ahmad-deeban/r3/',by:'أحمد ديبان'}]},
 {name:'أبو عمرو البصري',of:'عن أبي عمرو',n:[
  {id:'duri-abu-amr',name:'الدوري',mushaf:'duri-abu-amr',audio:Q3+'mahmoud-husary/r4/',by:'محمود خليل الحصري'},
  {id:'susi',name:'السوسي',mushaf:'susi',audio:IA+'Al-Quran_riwayat_As-Soosi_tilawat_abdulRashid_Sufi/',by:'عبد الرشيد صوفي'}]},
 {name:'ابن عامر الشامي',of:'عن ابن عامر',n:[
  {id:'hisham',name:'هشام',mushaf:'hisham',audio:IA+'nabil-hatim_hichem/',by:'نبيل حتيم'},
  {id:'ibn-dhakwan',name:'ابن ذكوان',mushaf:'ibn-dhakwan',audio:Q3+'muftah-saltani/r5/',by:'مفتاح السلطني',
   more:[{times:'ibn-dhakwan-afasy',audio:IA+'ddddddddd240822/',title:SPELL,by:AFASY}]}]},
 {name:'عاصم الكوفي',of:'عن عاصم',n:[
  {id:'shuba',name:'شعبة',mushaf:'shuba',audio:Q3+'ahmad-deeban/r2/',by:'أحمد ديبان',
   more:[{times:'shuba-afasy',audio:IA+'e61105_eeeeeeeaa/',title:{},by:AFASY,swap:AFASY_SHUBA}]},
  {id:'hafs',name:'حفص',mushaf:'hafs',audio:Q3+'mahmoud-husary/r1/',by:'محمود خليل الحصري',
   more:[{times:'hafs-afasy',audio:Q3+'mishary-alafasy/r1/',by:AFASY}]}]},
 {name:'حمزة الكوفي',of:'عن حمزة',n:[
  {id:'khalaf',name:'خلف',mushaf:'khalaf',audio:IA+'AbdulrasheedSoufi/',by:'عبد الرشيد صوفي'},
  {id:'khallad',name:'خلاد',mushaf:'khallad',audio:IA+'Al-Quran_riwayat_Khallad_tilawat_Moftah_Assultany/',by:'مفتاح السلطني',
   swap:{9:{audio:IA+'sltny-khllad-an-hamza/009.mp3'}}}]},
 {name:'الكسائي الكوفي',of:'عن الكسائي',n:[
  {id:'abu-harith',name:'أبو الحارث',mushaf:'abu-harith',audio:IA+'002_20210502/',by:'مفتاح السلطني'},
  {id:'duri-kisai',name:'الدوري',mushaf:'duri-kisai',audio:Q3+'muftah-saltani/r2/',by:'مفتاح السلطني',
   more:[{times:'duri-kisai-afasy',audio:IA+'s02509sssssssssss/',title:SPELL,by:AFASY}]}]},
 {name:'أبو جعفر المدني',of:'عن أبي جعفر',n:[
  {id:'ibn-wardan',name:'ابن وردان',mushaf:'ibn-wardan',audio:IA+'002_20210429_20210429_0736/',by:'أحمد خليل شاهين'},
  {id:'ibn-jammaz',name:'ابن جماز',mushaf:'ibn-jammaz',audio:IA+'002_20210430/',by:'مفتاح السلطني'}]},
 {name:'يعقوب الحضرمي',of:'عن يعقوب',n:[
  {id:'ruways',name:'رويس',mushaf:'ruways',audio:IA+'RowaisAnYaqoub/',by:'مفتاح السلطني',
   swap:{80:{audio:IA+'mofta7__alsaltany--rewayt--roways-3n-ya3qoob----604-part-full-quran-604-page--/585.mp3'}}},
  {id:'rawh',name:'روح',mushaf:'rawh',audio:IA+'Yasser-Alataly/',by:'ياسر السيد حسين العطالي',
   swap:{12:{audio:IA+'way2sona_20160115_2312/raoh_012.mp3',by:'يوسف بن نوح أحمد'}}}]},
 {name:'خلف العاشر',of:'عن خلف العاشر',n:[
  {id:'ishaq',name:'إسحاق',mushaf:'ishaq',audio:IA+'ishaq_an_khalaf/',by:'مفتاح السلطني',
   more:[AFASY_KHALAF],
   swap:{46:{audio:IA+'eshaq-3n-khaz/Eshaq-3n-Khalaf_046.mp3',by:'يوسف بن نوح أحمد'}}},
  {id:'idris',name:'إدريس',mushaf:'idris',audio:IA+'002_20210423/',by:'مفتاح السلطني',
   more:[AFASY_KHALAF]}]}
];

/* The app's contents. This is the only file to edit when a Mushaf or a recitation is added.

   MUSHAFS  one entry for each set of page images; each image holds four pages
            dir: how its image names begin, so 'b' means b1.webp, b2.webp and so on
            pages: number of pages · sp: page each surah starts on · jp: page each juz starts on
   READERS  the ten readers, each with two narrators
            mushaf: a name from MUSHAFS, or "" while its PDF has not been added
            audio:  a web address that ends in "/" and holds 001.mp3 to 114.mp3,
                    or the address of one .mp3 with the whole Quran, or "" while there is none
            by:     who is reciting                                                              */
const MADINA={
 pages:604,
 sp:[1,2,50,77,106,128,151,177,187,208,221,235,249,255,262,267,282,293,305,312,322,332,342,350,359,367,377,385,396,404,411,415,418,428,434,440,446,453,458,467,477,483,489,496,499,502,507,511,515,518,520,523,526,528,531,534,537,542,545,549,551,553,554,556,558,560,562,564,566,568,570,572,574,575,577,578,580,582,583,585,586,587,587,589,590,591,591,592,593,594,595,595,596,596,597,597,598,598,599,599,600,600,601,601,601,602,602,602,603,603,603,604,604,604],
 jp:[1,22,42,62,82,102,121,142,162,182,201,222,242,262,282,302,322,342,362,382,402,422,442,462,482,502,522,542,562,582]
};
const MUSHAFS={
 bazzi:{...MADINA,dir:'b'},
 qunbul:{...MADINA,dir:'u'}
};
const Q3='https://cdn.mp3quran.net/audio/';
const READERS=[
 {name:'نافع المدني',of:'عن نافع',n:[
  {id:'qalun',name:'قالون',mushaf:'',audio:Q3+'mahmoud-husary/r5/',by:'محمود خليل الحصري'},
  {id:'warsh',name:'ورش',mushaf:'',audio:Q3+'mahmoud-husary/r3/',by:'محمود خليل الحصري'}]},
 {name:'ابن كثير المكي',of:'عن ابن كثير',n:[
  {id:'bazzi',name:'البزي',mushaf:'bazzi',audio:Q3+'ahmad-deeban/r4/',by:'أحمد ديبان'},
  {id:'qunbul',name:'قنبل',mushaf:'qunbul',audio:Q3+'ahmad-deeban/r3/',by:'أحمد ديبان'}]},
 {name:'أبو عمرو البصري',of:'عن أبي عمرو',n:[
  {id:'duri-abu-amr',name:'الدوري',mushaf:'',audio:Q3+'mahmoud-husary/r4/',by:'محمود خليل الحصري'},
  {id:'susi',name:'السوسي',mushaf:'',audio:'',by:''}]},
 {name:'ابن عامر الشامي',of:'عن ابن عامر',n:[
  {id:'hisham',name:'هشام',mushaf:'',audio:'',by:''},
  {id:'ibn-dhakwan',name:'ابن ذكوان',mushaf:'',audio:Q3+'muftah-saltani/r5/',by:'مفتاح السلطني'}]},
 {name:'عاصم الكوفي',of:'عن عاصم',n:[
  {id:'shuba',name:'شعبة',mushaf:'',audio:Q3+'ahmad-deeban/r2/',by:'أحمد ديبان'},
  {id:'hafs',name:'حفص',mushaf:'',audio:Q3+'mahmoud-husary/r1/',by:'محمود خليل الحصري'}]},
 {name:'حمزة الكوفي',of:'عن حمزة',n:[
  {id:'khalaf',name:'خلف',mushaf:'',audio:'',by:''},
  {id:'khallad',name:'خلاد',mushaf:'',audio:'',by:''}]},
 {name:'الكسائي الكوفي',of:'عن الكسائي',n:[
  {id:'abu-harith',name:'أبو الحارث',mushaf:'',audio:'',by:''},
  {id:'duri-kisai',name:'الدوري',mushaf:'',audio:Q3+'muftah-saltani/r2/',by:'مفتاح السلطني'}]},
 {name:'أبو جعفر المدني',of:'عن أبي جعفر',n:[
  {id:'ibn-wardan',name:'ابن وردان',mushaf:'',audio:'',by:''},
  {id:'ibn-jammaz',name:'ابن جماز',mushaf:'',audio:'',by:''}]},
 {name:'يعقوب الحضرمي',of:'عن يعقوب',n:[
  {id:'ruways',name:'رويس',mushaf:'',audio:'',by:''},
  {id:'rawh',name:'روح',mushaf:'',audio:'',by:''}]},
 {name:'خلف العاشر',of:'عن خلف العاشر',n:[
  {id:'ishaq',name:'إسحاق',mushaf:'',audio:'',by:''},
  {id:'idris',name:'إدريس',mushaf:'',audio:'',by:''}]}
];

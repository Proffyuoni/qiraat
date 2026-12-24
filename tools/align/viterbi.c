/* Fit a known text to a recording, one 40 ms frame at a time.
   States: for every letter a "spoken" and an "after" state; before every word a "between" and a "filler" state.
   The filler state takes in sounds that are not in the text: the isti'adha, or words said again.
   Only a window of states around the best one is kept, so long surahs stay cheap. */
#include <stdlib.h>
#include <string.h>
#include <float.h>
/* kind[s]: 0 spoken letter, 1 after a letter, 2 between words, 3 filler */
int fit(const float*lp,int T,int V,const unsigned char*kind,const unsigned char*tok,int S,int W,float pen,int*path){
  float*a=malloc(4L*W),*b=malloc(4L*W);unsigned char*bp=malloc((long)T*W);int*lo=malloc(4L*T);
  if(!a||!b||!bp||!lo)return-1;
  int l=0;for(int i=0;i<W;i++)a[i]=-FLT_MAX;
  a[0]=0;a[1]=0; /* start between words or in filler */
  for(int t=0;t<T;t++){
    const float*p=lp+(long)t*V;float mx=p[0];for(int v=1;v<V;v++)if(p[v]>mx)mx=p[v];
    float e2=p[0]>p[V-1]?p[0]:p[V-1],ef=mx-pen;
    int nl=l;if(t){int bi=0;for(int i=1;i<W;i++)if(a[i]>a[bi])bi=i;nl=l+bi-W/2;if(nl<l)nl=l;if(nl>S-W)nl=S-W;if(nl<0)nl=0;}
    lo[t]=nl;
    for(int i=0;i<W;i++){
      int s=nl+i;if(s>=S){b[i]=-FLT_MAX;continue;}
      float m=-FLT_MAX;int d=0;
      #define P(k) {int j=s-(k)-l;if(j>=0&&j<W&&a[j]>m){m=a[j];d=(k);}}
      if(t==0){m=(s<2)?0:-FLT_MAX;d=0;}
      else{ P(0)
        if(kind[s]==0){ P(1) P(2)                         /* from after/between, or straight from the filler */
          if(kind[s-1]==1&&tok[s]==tok[s-2]) {m=-FLT_MAX;d=0;P(0) P(1)} /* a doubled letter needs a gap */
          if(kind[s-1]==3) { P(3) if(s>3){ if(tok[s]!=tok[s-4]) P(4) } } }  /* word start: between is s-2, previous word's last letter s-4, its after s-3 */
        else if(kind[s]==1) { P(1) }
        else if(kind[s]==2) { P(1) P(2) if(s>=1&&kind[s+1]==3) {int j=s+1-l;if(j>=0&&j<W&&a[j]>m){m=a[j];d=7;}} }
        else { P(1) P(2) P(3) } }
      float e=kind[s]==0?p[tok[s]]:kind[s]==1?p[0]:kind[s]==2?e2:ef;
      if(kind[s]!=3&&e<-9)e=-9;
      b[i]=m==-FLT_MAX?m:m+e;bp[(long)t*W+i]=d;
    }
    float bm=-FLT_MAX;for(int i=0;i<W;i++)if(b[i]>bm)bm=b[i];
    for(int i=0;i<W;i++)a[i]=b[i]==-FLT_MAX?b[i]:b[i]-bm;
    l=nl;
  }
  int bs=-1;float m=-FLT_MAX;for(int s=S-4;s<S;s++){int j=s-l;if(j>=0&&j<W&&a[j]>m){m=a[j];bs=s;}}
  if(bs<0){free(a);free(b);free(bp);free(lo);return 1;}
  for(int t=T-1;t>=0;t--){path[t]=bs;int d=bp[(long)t*W+bs-lo[t]];bs=d==7?bs+1:bs-d;}
  free(a);free(b);free(bp);free(lo);return 0;}

#include <bits/stdc++.h>
using namespace std; typedef double D;
struct Pad{D x,y;int net;}; struct Comp{string n;int side,fix;D x,y;int rot,bot;D gap,e[4];vector<Pad>p;};
vector<Comp>C;struct Pair{int i,k,j,m;D w;};vector<Pair>P;vector<D>NW;vector<vector<pair<int,int>>>NP;vector<array<D,4>>O;
vector<vector<int>>CP,CN; const D HB=12.3;int KM=-1,KD=-1;
struct R{D a,b,c,d;};
inline void tf(const Comp&c,D x,D y,D&X,D&Y){ if(c.bot)x=-x; D t; switch(c.rot){case 1:t=x;x=-y;y=t;break;case 2:x=-x;y=-y;break;case 3:t=x;x=y;y=-t;break;} X=c.x+x;Y=c.y+y;}
R box(const Comp&c,D g=0){D a,b,e,f;tf(c,c.e[0],c.e[1],a,b);tf(c,c.e[2],c.e[3],e,f);return{min(a,e)-g,min(b,f)-g,max(a,e)+g,max(b,f)+g};}
inline D ov(const R&p,const R&q){D x=min(p.c,q.c)-max(p.a,q.a),y=min(p.d,q.d)-max(p.b,q.b);return x>1e-9&&y>1e-9?x*y+0.25*min(x,y)+.02:0;}
D SP=3;
D self(int i){Comp&c=C[i];if(c.fix==1)return 0;R b=box(c,0);D m=(i==KM||i==KD)?1.1:0.3,r=0; 
 if(c.fix!=2){r+=max(0.,-HB+m-b.a)+max(0.,b.c-HB+m)+max(0.,-HB+m-b.b)+max(0.,b.d-HB+m);}
 r*=3;
 if(c.bot){R q=box(c,0.15);for(auto&o:O)r+=ov(q,{o[0],o[1],o[2],o[3]});
}
 for(int s=-1;s<2;s+=2){D dx=max(max(b.a-11.5*s,0.),11.5*s-b.c),dy=max(max(b.b+11.5,0.),-11.5-b.d),h=hypot(dx,dy);if(h<2.85)r+=(2.85-h)*1.5+.1;}
 for(int k:{KM,KD})if(c.bot){Comp&u=C[k];D h=k==KD?1.05:.85;r+=ov(box(c,.2),{u.x-h,u.y-h,u.x+h,u.y+h});}
 return r;}
D pairov(int i,int j){if(C[i].bot!=C[j].bot)return 0;D g=max(C[i].gap,C[j].gap);R a=box(C[i],g),b=box(C[j],g);
 // gap between = max-style: use sum = gi+gj but at least
 return ov(a,b);}
D soft(int i,int j){if(C[i].bot!=C[j].bot)return 0;D g=.28;R a=box(C[i],g),b=box(C[j],g);D x=min(a.c,b.c)-max(a.a,b.a),y=min(a.d,b.d)-max(a.b,b.b);return x>0&&y>0?min(min(x,y),.5):0;}
D pcost(const Pair&q){D a,b,c,d;tf(C[q.i],C[q.i].p[q.k].x,C[q.i].p[q.k].y,a,b);tf(C[q.j],C[q.j].p[q.m].x,C[q.j].p[q.m].y,c,d);D l=hypot(a-c,b-d);return q.w*(l+0.06*l*l+(C[q.i].bot!=C[q.j].bot?(q.w>=5?1.6:0.7):0));}
D ncost(int n){D a=1e9,b=1e9,c=-1e9,d=-1e9;int t=0,u=0;for(auto&z:NP[n]){D x,y;tf(C[z.first],C[z.first].p[z.second].x,C[z.first].p[z.second].y,x,y);a=min(a,x);b=min(b,y);c=max(c,x);d=max(d,y);(C[z.first].bot?u:t)++;}return NW[n]*(c-a+d-b+((t&&u)?.5:0));}
D AW=0;set<string>FREE={"L_BUCK","U_BUCK","C_BUCK_IN","C_BOOTSTRAP","R_PD","C_PD","D_TVS","C_BULK","R_FB_TOP","R_FB_BOT","C_BUCK_OUT1","C_BUCK_OUT2","TP_GND"};vector<array<D,4>>AN;
D anch(int i){if(AW==0||C[i].fix==1||FREE.count(C[i].n))return 0;Comp&c=C[i];D d=hypot(c.x-AN[i][0],c.y-AN[i][1]);return AW*(min(d,1.)+.35*min(d,6.)+(c.bot!=AN[i][3]?3:0)+(c.rot!=AN[i][2]?1.2:0));}

D local(int i,D ow){D r=0,o=self(i);D s=0;for(int j=0;j<(int)C.size();j++)if(j!=i){o+=pairov(i,j);s+=soft(i,j);}r=o*ow+s*.35*SP+anch(i);if(i==KM||i==KD)for(int j=0;j<(int)C.size();j++)if(C[j].bot&&C[j].fix!=1){D h=i==KD?1.05:.85;r+=ow*ov(box(C[j],.2),{C[i].x-h,C[i].y-h,C[i].x+h,C[i].y+h});}for(int q:CP[i])r+=pcost(P[q]);for(int n:CN[i])r+=ncost(n);return r;}
int main(int ac,char**av){int seed=atoi(av[1]);D iters=atof(av[2]);ifstream f("/tmp/place.in");int n;f>>n;map<string,int>NI;vector<vector<string>>pn(n);C.resize(n);
 for(auto&c:C){int k,r;D z;f>>c.n>>c.side>>c.fix>>c.x>>c.y>>r>>c.bot>>c.gap;c.rot=r/90;for(D&v:c.e)f>>v;f>>k;c.p.resize(k);for(int i=0;i<k;i++){string s;f>>c.p[i].x>>c.p[i].y>>s;pn[&c-&C[0]].push_back(s);}}
 int m;f>>m;P.resize(m);for(auto&q:P)f>>q.i>>q.k>>q.j>>q.m>>q.w;int nn;f>>nn;NW.resize(nn);NP.resize(nn);for(int i=0;i<nn;i++){string s;f>>s>>NW[i];NI[s]=i;}
 for(int i=0;i<n;i++){if(C[i].n=="U_MCU")KM=i;if(C[i].n=="U_DRV")KD=i;}int no;f>>no;O.resize(no);for(auto&o:O)for(D&v:o)f>>v;
 CP.resize(n);CN.resize(n);for(int i=0;i<m;i++){CP[P[i].i].push_back(i);CP[P[i].j].push_back(i);}
 for(int i=0;i<n;i++){set<int>s;for(int k=0;k<(int)pn[i].size();k++){auto it=NI.find(pn[i][k]);if(it!=NI.end()){NP[it->second].push_back({i,k});s.insert(it->second);}}CN[i].assign(s.begin(),s.end());}
 mt19937_64 g(seed);auto U=[&]{return (g()>>11)*(1.0/9007199254740992.0);};
 auto snapJ=[&](Comp&c,int e,D t){D q=HB-3.08;t=max(-8.,min(8.,t));if(e==0){c.rot=1;c.x=q;c.y=min(t,0.5);}else if(e==1){c.rot=0;c.x=t;c.y=-q;}else{c.rot=3;c.x=-q;c.y=min(t,.5);}c.x=round(c.x*20)/20;c.y=round(c.y*20)/20;};
 for(auto&c:C)if(c.fix!=1){c.x=U()*20-10;c.y=U()*20-12;c.rot=g()%4;c.bot=c.side==2?g()%2:c.side;if(c.fix==2)snapJ(c,g()%3,0);}
 if(ac>4){ifstream h(av[4]);string s;D x,y;int r,b;map<string,array<D,4>>mm;while(h>>s>>x>>y>>r>>b)mm[s]={x,y,(D)r,(D)b};for(auto&c:C)if(c.fix!=1&&mm.count(c.n)){auto&a=mm[c.n];c.x=a[0];c.y=a[1];c.rot=(int)a[2]/90;c.bot=a[3];}}
 for(auto&c:C)AN.push_back({c.x,c.y,(D)c.rot,(D)c.bot});if(ac>6)AW=atof(av[6]);
 vector<int>mv;for(int i=0;i<n;i++)if(C[i].fix!=1)mv.push_back(i);
 D T0=ac>5?atof(av[5]):ac>4?1.5:25,T1=.03;
 for(D it=0;it<iters;it++){D t=it/iters,T=T0*pow(T1/T0,t),ow=2+150*t*t*t;int i=mv[g()%mv.size()];Comp&c=C[i];D rg=max(.1,(AW>0?4:12)*pow(1-t,2.)+.15);D r=U();
  if(r<.12&&c.fix!=2){int j=mv[g()%mv.size()];if(j==i||C[j].fix==2)continue;Comp&e=C[j];if(c.bot!=e.bot&&(c.side!=2||e.side!=2))continue;Comp a=c,b=e;D o=local(i,ow)+local(j,ow)-0;swap(c.x,e.x);swap(c.y,e.y);swap(c.bot,e.bot);D w=local(i,ow)+local(j,ow);if(w>o&&U()>exp((o-w)/T)){c=a;e=b;}continue;}
  D ox=c.x,oy=c.y;int orr=c.rot,ob=c.bot;D o=local(i,ow);
  if(c.fix==2){int e=c.rot==1?0:c.rot==0?1:2;D tt=e==1?c.x:c.y;if(U()<.15)e=g()%3;snapJ(c,e,tt+(U()-.5)*rg);}
  else{ if(r<.27)c.rot=g()%4;else if(r<.37&&c.side==2)c.bot^=1;if(r>.2){c.x+=(U()-.5)*2*rg;c.y+=(U()-.5)*2*rg;c.x=round(c.x*20)/20;c.y=round(c.y*20)/20;c.x=max(-12.,min(12.,c.x));c.y=max(-12.,min(12.,c.y));}}
  D w=local(i,ow);if(w>o&&U()>exp((o-w)/T)){c.x=ox;c.y=oy;c.rot=orr;c.bot=ob;}}
 D o=0,w=0,q=0;for(int i=0;i<n;i++){D s=self(i);if(s>0)fprintf(stderr," self %s %.3f\n",C[i].n.c_str(),s);o+=s;for(int j=0;j<i;j++){D v=pairov(i,j);if(v>0)fprintf(stderr," ov %s %s %.3f\n",C[i].n.c_str(),C[j].n.c_str(),v);o+=v;}}
 for(auto&z:P)w+=pcost(z);for(int i=0;i<nn;i++)q+=ncost(i);fprintf(stderr,"seed %d overlap %.3f pairs %.1f nets %.1f total %.1f\n",seed,o,w,q,w+q+60*o);
 ofstream u(av[3]);for(auto&c:C)u<<c.n<<" "<<c.x<<" "<<c.y<<" "<<c.rot*90<<" "<<c.bot<<"\n";}

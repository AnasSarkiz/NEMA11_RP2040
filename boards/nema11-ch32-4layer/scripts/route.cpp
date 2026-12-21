#include <bits/stdc++.h>
using namespace std; typedef double D; typedef float F;
const D G=.05,HB=12.3;const int N=493,NC=N*N,NL=4; // layers 0 top 1 in1 2 in2 3 bot
const D HW[2]={.075,.15},VR=.225,CL=.15,M=.004;
struct Pad{int net,side;D x,y,w,h,tw,th;int ep;string n;};vector<Pad>P;struct Net{string n;int wide;vector<int>p;};vector<Net>T;
vector<array<D,3>>H;vector<array<D,2>>EV;
int16_t stT[2][NL][NC],stV[NC];uint8_t occT[2][NL][NC],occV[NC];F hist[NL][NC],hV[NC];uint8_t viaPad[NC]; // 1 normal pad,2 ep
inline D cx(int i){return (i%N)*G-HB;}inline D cy(int i){return (i/N)*G-HB;}inline int id(D x,D y){int a=lround((x+HB)/G),b=lround((y+HB)/G);return b*N+a;}
D rd(D x,D y,const Pad&p){D a=max(fabs(x-p.x)-p.w/2,0.),b=max(fabs(y-p.y)-p.h/2,0.);return hypot(a,b);}
void own(int16_t&s,int net){if(s==0)s=net;else if(s!=net)s=-1;}
struct Seg{int a,b,l,w;};struct Route{vector<Seg>s;vector<int>v;vector<pair<int*,int>>d;vector<int>cT[2][NL],cV;bool done=false;int fail=0;};vector<Route>RT;
vector<pair<int,int>>disc(D r){vector<pair<int,int>>o;int k=ceil(r/G);for(int y=-k;y<=k;y++)for(int x=-k;x<=k;x++)if(hypot(x,y)*G<r-1e-9)o.push_back({x,y});return o;}
vector<pair<int,int>>dTT[2][2],dTV[2],dVT[2],dVV;
vector<int>mk;int mkc=0;vector<int>mkA[2][NL],mkV;
void stamp(int c,const vector<pair<int,int>>&d,vector<int>&m,vector<int>&out){int X=c%N,Y=c/N;for(auto&q:d){int x=X+q.first,y=Y+q.second;if(x<0||y<0||x>=N||y>=N)continue;int k=y*N+x;if(m[k]!=mkc){m[k]=mkc;out.push_back(k);}}}
void commit(Route&r){mkc++;auto tr=[&](int c,int l,int w){for(int k=0;k<2;k++)stamp(c,dTT[w][k],mkA[k][l],r.cT[k][l]);stamp(c,dTV[w],mkV,r.cV);};
 for(auto&s:r.s){int dx=s.b%N-s.a%N,dy=s.b/N-s.a/N;int n=max(abs(dx),abs(dy));int sx=(dx>0)-(dx<0),sy=(dy>0)-(dy<0);for(int i=0;i<=n;i++)tr(s.a+i*(sy*N+sx),s.l,s.w);}
 for(int v:r.v){for(int l=0;l<NL;l++)for(int k=0;k<2;k++)stamp(v,dVT[k],mkA[k][l],r.cT[k][l]);stamp(v,dVV,mkV,r.cV);}
 for(int k=0;k<2;k++)for(int l=0;l<NL;l++)for(int c:r.cT[k][l])occT[k][l][c]++;for(int c:r.cV)occV[c]++;r.done=true;}
void rip(Route&r){if(r.done){for(int k=0;k<2;k++)for(int l=0;l<NL;l++){for(int c:r.cT[k][l])occT[k][l][c]--;r.cT[k][l].clear();}for(int c:r.cV)occV[c]--;r.cV.clear();}r.s.clear();r.v.clear();r.done=false;r.fail=0;}
F pf=.5;bool quietf=false;F PFCAP=40;vector<F>g;vector<int>from;vector<uint8_t>nw,cl;vector<int>ep_;int epoch=0;
D I1=7,VC=.9,VP=12;
int conf(Route&r){int n=0;for(auto&s:r.s){int dx=s.b%N-s.a%N,dy=s.b/N-s.a/N,m=max(abs(dx),abs(dy));int st=((dy>0)-(dy<0))*N+(dx>0)-(dx<0);for(int i=0;i<=m;i++){int c=s.a+i*st;if(occT[s.w][s.l][c]>1){n++;hist[s.l][c]+=.35;}}}for(int v:r.v)if(occV[v]>1){n+=3;hV[v]+=.7;for(int l=0;l<NL;l++)hist[l][v]+=.1;}return n;}
void routeNet(int ni,mt19937&rg){Net&t=T[ni];Route&r=RT[ni];rip(r);int nid=ni+1;bool gnd=t.n=="GND";F PF=pf*((t.n=="XIN"||t.n=="XTAL_OUT"||t.n=="XOUT"||t.n=="MCU_DM"||t.n=="MCU_DP")&&pf<100?.12f:1.f); // crystal and USB keep their short paths

 static vector<uint8_t>tree(NL*NC),hole(NC);fill(tree.begin(),tree.end(),0);fill(hole.begin(),hole.end(),0);
 auto hd=disc(.5);auto addHole=[&](int c){for(auto&q:hd){int x=c%N+q.first,y=c/N+q.second;if(x>=0&&y>=0&&x<N&&y<N)hole[y*N+x]=1;}};
 vector<int>src;vector<vector<int>>pc(t.p.size());vector<char>con(t.p.size(),0);
 auto cells=[&](const Pad&p){vector<int>o;int a=ceil((p.x-p.tw/2+.03+HB)/G),b=floor((p.x+p.tw/2-.03+HB)/G),c=ceil((p.y-p.th/2+.03+HB)/G),d=floor((p.y+p.th/2-.03+HB)/G);for(int y=max(c,0);y<=min(d,N-1);y++)for(int x=max(a,0);x<=min(b,N-1);x++)for(int l=0;l<NL;l++){if(p.side==2||(p.side==0&&l==0)||(p.side==1&&l==3))o.push_back(l*NC+y*N+x);}return o;};
 static vector<int>goal(NL*NC,-1);vector<int>gs;for(size_t i=0;i<t.p.size();i++){pc[i]=cells(P[t.p[i]]);for(int c:pc[i]){goal[c]=i;gs.push_back(c);}if(P[t.p[i]].side==2)for(D z=-.55;z<=.56;z+=.1)addHole(id(P[t.p[i]].x,P[t.p[i]].y+z));}
 auto addTree=[&](int c){if(!tree[c]){tree[c]=1;src.push_back(c);}};
 int left=0;if(gnd){for(auto&e:EV){int c=id(e[0],e[1]);if(stV[c]!=0&&stV[c]!=nid)continue;r.v.push_back(c);addHole(c);for(int l=0;l<NL;l++)addTree(l*NC+c);}
  for(size_t i=0;i<t.p.size();i++){Pad&p=P[t.p[i]];bool has=p.side==2;if(p.ep)for(int v:r.v)if(rd(cx(v),cy(v),p)==0)has=true;if(has){con[i]=1;for(int c:pc[i])addTree(c);}}}
 else{int s=rg()%t.p.size();con[s]=1;for(int c:pc[s])addTree(c);}
 for(char c:con)left+=!c;
 int wc=t.wide;D nf=wc==2?3.0:wc==1?1.6:1;
 auto tcost=[&](int l,int c,uint8_t&w)->F{F best=1e9;if(wc){int s=stT[1][l][c];if(s==0||s==nid){best=1+PF*occT[1][l][c]*(1);w=1;}}int s=stT[0][l][c];if(s==0||s==nid){F q=nf*(1+PF*occT[0][l][c]);if(q<best){best=q;w=0;}}if(best>=1e8)return -1;return best*(1+hist[l][c])*(l==1?I1:1);};
 typedef pair<F,int>Q;
 while(left){ // one connection
  vector<array<F,4>>gb;for(size_t i=0;i<t.p.size();i++)if(!con[i]){Pad&p=P[t.p[i]];gb.push_back({(F)(p.x-p.w/2),(F)(p.y-p.h/2),(F)(p.x+p.w/2),(F)(p.y+p.h/2)});}
  size_t pickg=0;if(gnd){ // reverse: route from one pad to plane or tree
   for(size_t i=0;i<t.p.size();i++)if(!con[i]){pickg=i;break;}}
  auto h=[&](int c)->F{if(gnd)return 0;F X=cx(c),Y=cy(c),b=1e9;for(auto&q:gb){F a=max(max(q[0]-X,X-q[2]),0.f),d=max(max(q[1]-Y,Y-q[3]),0.f);F o=max(a,d)+.4142f*min(a,d);b=min(b,o);}return b*.98;};
  epoch++;priority_queue<Q,vector<Q>,greater<Q>>q;auto seed=[&](int c){g[c]=0;from[c]=-1;ep_[c]=epoch;nw[c]=0;q.push({h(c%NC),c});};
  if(gnd)for(int c:pc[pickg])seed(c);else for(int c:src)seed(c);
  int end=-1;bool byVia=false;
  while(!q.empty()){auto[f,c]=q.top();q.pop();int l=c/NC,k=c%NC;if(f>g[c]+h(k)+1e-3)continue;
   if(gnd?(tree[c]):(goal[c]>=0&&!con[goal[c]])){end=c;break;}
   if(gnd&&l==1){end=c;break;}
   int X=k%N,Y=k/N;
   for(int d=0;d<8;d++){static const int dx[]={1,1,0,-1,-1,-1,0,1},dy[]={0,1,1,1,0,-1,-1,-1};int x=X+dx[d],y=Y+dy[d];if(x<0||y<0||x>=N||y>=N)continue;int m=y*N+x,u=l*NC+m;uint8_t w=0;F tc=tcost(l,m,w);if(tc<0)continue;F ng=g[c]+tc*((d&1)?.0707f:.05f);if(ep_[u]!=epoch||ng<g[u]-1e-6){ep_[u]=epoch;g[u]=ng;from[u]=c;nw[u]=w;q.push({ng+h(m),u});}}
   int s=stV[k];if((s==0||s==nid)&&!hole[k]){D vb=VC*(viaPad[k]==1?VP:viaPad[k]==2?.5:1);F vc=vb*(1+PF*occV[k])*(1+hV[k]);for(int z=0;z<NL;z++)if(z!=l){if(gnd&&z!=1)continue;int u=z*NC+k;F ng=g[c]+vc;if(ep_[u]!=epoch||ng<g[u]-1e-6){ep_[u]=epoch;g[u]=ng;from[u]=c;nw[u]=0;q.push({ng+h(k),u});}}}
  }
  if(end<0){if(!quietf)printf("unreachable %s %s\n",t.n.c_str(),gnd?P[t.p[pickg]].n.c_str():"");r.fail++;if(gnd){con[pickg]=1;left--;continue;}break;}
  int c=end;while(from[c]>=0){int p=from[c];if(p/NC!=c/NC){r.v.push_back(c%NC);addHole(c%NC);for(int l=0;l<NL;l++)addTree(l*NC+c%NC);}else{ // width: min of both ends
     int w=min(nw[c],wc?(uint8_t)(from[p]<0||from[p]/NC!=p/NC? nw[c]:nw[p]):(uint8_t)0);
     r.s.push_back({p%NC,c%NC,c/NC,w});addTree(c);}addTree(p);c=p;}
  if(gnd){con[pickg]=1;left--;for(int x:pc[pickg])addTree(x);}
  else{int i=goal[end];con[i]=1;left--;for(int x:pc[i])addTree(x);}
 }
 for(int c:gs)goal[c]=-1;commit(r);}
int main(int ac,char**av){ifstream f(av[1]);int n;f>>n;T.resize(n);for(auto&t:T)f>>t.n>>t.wide;f>>n;P.resize(n);for(int i=0;i<n;i++){auto&p=P[i];f>>p.net>>p.side>>p.x>>p.y>>p.w>>p.h>>p.tw>>p.th>>p.ep>>p.n;if(p.net>=0)T[p.net].p.push_back(i);}f>>n;H.resize(n);for(auto&h:H)f>>h[0]>>h[1]>>h[2];f>>n;EV.resize(n);for(auto&h:EV)f>>h[0]>>h[1];
 int maxit=atoi(av[3]);int sd=ac>4?atoi(av[4]):1;if(ac>6)PFCAP=atof(av[6]);
 for(int a=0;a<2;a++){for(int b=0;b<2;b++)dTT[a][b]=disc(HW[a]+HW[b]+CL+M);dTV[a]=disc(HW[a]+VR+CL+M);dVT[a]=dTV[a];}dVV=disc(2*VR+CL+M);
 for(int k=0;k<2;k++)for(int l=0;l<NL;l++)mkA[k][l].assign(NC,0);mkV.assign(NC,0);
 for(int c=0;c<NC;c++){D x=cx(c),y=cy(c),e=HB-max(fabs(x),fabs(y));for(int l=0;l<NL;l++)for(int k=0;k<2;k++)if(e<.25+HW[k]-1e-6)stT[k][l][c]=-1;if(e<.25+VR-1e-6)stV[c]=-1;
  {D nd=y>11.65?fabs(x)-1.2:hypot(x,y-11.65)-1.2;for(int l=0;l<NL;l++)for(int k=0;k<2;k++)if(nd<.25+HW[k])stT[k][l][c]=-1;if(nd<.25+VR)stV[c]=-1;}   // lid-screw notch
  D hd=hypot(fabs(x)-11.5,y+11.5);for(int l=0;l<NL;l++)for(int k=0;k<2;k++)if(hd<2.8+HW[k])stT[k][l][c]=-1;if(hd<2.8+VR)stV[c]=-1;
  for(auto&h:H){D d=hypot(x-h[0],y-h[1])-h[2]/2;for(int l=0;l<NL;l++)for(int k=0;k<2;k++)if(d<.2+HW[k])stT[k][l][c]=-1;if(d<.25+VR)stV[c]=-1;}}
 for(auto&p:P){int nid=p.net>=0?p.net+1:-1;D R=.8;int a=max(0.,floor((p.x-p.w/2-R+HB)/G)),b=min(N-1.,ceil((p.x+p.w/2+R+HB)/G)),c0=max(0.,floor((p.y-p.h/2-R+HB)/G)),d=min(N-1.,ceil((p.y+p.h/2+R+HB)/G));
  for(int y=c0;y<=d;y++)for(int x=a;x<=b;x++){int c=y*N+x;D q=rd(cx(c),cy(c),p);for(int l=0;l<NL;l++)if(p.side==2||(p.side==0&&l==0)||(p.side==1&&l==3))for(int k=0;k<2;k++)if(q<CL+HW[k]+M)own(stT[k][l][c],nid);if(q<CL+VR+M)own(stV[c],nid);if(q<VR+.0){if(p.ep)viaPad[c]=2;else if(p.net>=0&&viaPad[c]!=2)viaPad[c]=1;}if(p.side==2&&q<.2)stV[c]=-1;}}
 g.assign(NL*NC,0);from.assign(NL*NC,0);nw.assign(NL*NC,0);ep_.assign(NL*NC,0);RT.resize(T.size());mt19937 rg(sd);
 vector<int>o(T.size());iota(o.begin(),o.end(),0);auto span=[&](int i){D a=1e9,b=1e9,c=-1e9,d=-1e9;for(int k:T[i].p){a=min(a,P[k].x);b=min(b,P[k].y);c=max(c,P[k].x);d=max(d,P[k].y);}return c-a+d-b+(T[i].n=="GND"?-100:0);};sort(o.begin(),o.end(),[&](int a,int b){return span(a)<span(b);});
 int bestc=1e9;auto dump=[&]{ofstream u(av[2]);for(size_t i=0;i<T.size();i++){for(auto&s:RT[i].s)u<<"S "<<T[i].n<<" "<<s.l<<" "<<s.w<<" "<<cx(s.a)<<" "<<cy(s.a)<<" "<<cx(s.b)<<" "<<cy(s.b)<<"\n";for(int v:RT[i].v)u<<"V "<<T[i].n<<" "<<cx(v)<<" "<<cy(v)<<"\n";}};
 auto t0=chrono::steady_clock::now();vector<char>bad(T.size(),1);
 if(ac>7){ // warm start from an earlier route file: only nets that no longer fit are rerouted
  ifstream w(av[7]);string k,nm;map<string,int>ix;for(size_t i=0;i<T.size();i++)ix[T[i].n]=i;
  while(w>>k>>nm){int i=ix.at(nm);if(k=="S"){int l,q;D a,b,c,d;w>>l>>q>>a>>b>>c>>d;RT[i].s.push_back({id(a,b),id(c,d),l,q});}else{D a,b;w>>a>>b;RT[i].v.push_back(id(a,b));}}
  for(size_t i=0;i<T.size();i++)commit(RT[i]);string rp=ac>8?string(",")+av[8]+",":"";
  for(size_t i=0;i<T.size();i++){int nid=i+1;bool b=rp.find(","+T[i].n+",")!=string::npos;
   for(auto&s:RT[i].s)for(int c:{s.a,s.b}){int q=stT[s.w][s.l][c];if(q!=0&&q!=nid)b=true;}for(int v:RT[i].v){int q=stV[v];if(q!=0&&q!=nid)b=true;}
   bad[i]=b;if(b)printf("reroute %s\n",T[i].n.c_str());}}
 for(int it=0;it<maxit;it++){int re=0;for(int i:o)if(bad[i]){routeNet(i,rg);re++;}
  int cf=0,nb=0,fl=0;string who;D len=0;int vias=0;for(size_t i=0;i<T.size();i++){int c=conf(RT[i]);cf+=c;fl+=RT[i].fail;bad[i]=c>0||RT[i].fail;nb+=bad[i];if(bad[i])who+=" "+T[i].n+(RT[i].fail?"!":"");for(auto&s:RT[i].s)len+=hypot(cx(s.a)-cx(s.b),cy(s.a)-cy(s.b));vias+=RT[i].v.size();}
  D el=chrono::duration<D>(chrono::steady_clock::now()-t0).count();
  if(it%10==0||nb==0||it==maxit-1){printf("it %d t %.0f rerouted %d bad %d conf %d fail %d len %.0f vias %d pf %.1f%s\n",it,el,re,nb,cf,fl,len,vias,pf,nb<14?who.c_str():"");fflush(stdout);}
  if(cf+1000*fl<bestc){bestc=cf+1000*fl;dump();}
  if(!nb)break;quietf=true;pf=min(pf*1.12f,PFCAP);shuffle(o.begin(),o.end(),rg);if(ac>5&&el>atof(av[5]))break;
 }
 printf("best %d\n",bestc);
 if(bestc==0){memset(hist,0,sizeof hist);memset(hV,0,sizeof hV);pf=500;VP=40;I1=12;
  auto met=[&](int i){Route&r=RT[i];D m=0;int wc=T[i].wide;for(auto&s:r.s){D L=hypot(cx(s.a)-cx(s.b),cy(s.a)-cy(s.b));m+=L*(s.l==1?I1:1)*(wc&&!s.w?(wc==2?6.0:1.6):1);}for(int v:r.v)m+=VC*(viaPad[v]==1?VP:viaPad[v]==2?.5:1);return m;};
  for(int ps=0;ps<12;ps++){D tot=0;int ac2=0;shuffle(o.begin(),o.end(),rg);for(int i:o){D m0=met(i);auto ss=RT[i].s;auto vv=RT[i].v;bool ok=false;for(int tr=0;tr<(T[i].p.size()>2&&T[i].n!="GND"?3:1);tr++){routeNet(i,rg);bool bad=RT[i].fail>0;for(auto&s:RT[i].s){int dx=s.b%N-s.a%N,dy=s.b/N-s.a/N,m=max(abs(dx),abs(dy));int st=((dy>0)-(dy<0))*N+(dx>0)-(dx<0);for(int q=0;q<=m;q++)if(occT[s.w][s.l][s.a+q*st]>1)bad=true;}for(int v:RT[i].v)if(occV[v]>1)bad=true;if(!bad&&met(i)<m0-1e-6){m0=met(i);ss=RT[i].s;vv=RT[i].v;ok=true;}}
    rip(RT[i]);RT[i].s=ss;RT[i].v=vv;commit(RT[i]);ac2+=ok;tot+=m0;}
   D len=0,i1=0;int v=0,vp=0;for(auto&r:RT){for(auto&s:r.s){D L=hypot(cx(s.a)-cx(s.b),cy(s.a)-cy(s.b));len+=L;if(s.l==1)i1+=L;}v+=r.v.size();for(int q:r.v)vp+=viaPad[q]==1;}
   printf("opt %d improved %d metric %.0f len %.0f in1 %.0f vias %d inpad %d\n",ps,ac2,tot,len,i1,v,vp);fflush(stdout);dump();if(!ac2)break;}}}

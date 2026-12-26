// Unreal Engine Custom node from M_LacquerDress
float3 P=Loc-float3(90.,-790.,0.);
float3 Ctr=float3(ID0.x*100.,-ID0.y*100.,ID1.x*100.);
float time=Tsec;
float seed=ID1.y;
if (seed<-1) {
float g=smoothstep(0.,.61,time-(8.376+(210.-P.z)*.00717));
float a=(1.-g)*1.48;
float2 p2=float2(P.x*cos(a)-P.y*sin(a), P.x*sin(a)+P.y*cos(a));
return float3(p2*g-P.xy, (1.-g)*(218.-P.z)+13.*sin(3.14159*g));
}
if(seed>3){
 float off=seed-4.;
 float t=time-14.76-.47*off;
 float s=saturate(t/.5);
 float growth=s*s*(3.-2.*s);
 float h=max(0,t-.38);
 float3 q=(P-Ctr)*growth+Ctr;
 q.z=P.z*growth+abs(sin(h*14.))*exp(-6.*h)*11.4-(1.-growth)*2.;
 return (t>1.1)?float3(0,0,0):q-P;
}
if (seed>1.5){
 float t=time-10.0;
 float k=1.-smoothstep(0.,.98,t);
 float a=k*5.6;
 float2 rot=float2(P.x*cos(a)-P.y*sin(a),P.x*sin(a)+P.y*cos(a));
 return float3(rot-P.xy,95.*k+sin(max(0.,t-.91)*17.)*exp(-7.*max(0.,t-.91))*6.);
}
float t=time-(8.16+seed*.54+.0067*Ctr.z);
float s=smoothstep(.0,1.28,t);
float k=1.-s;
float a=k*(seed<.5?4.78:-4.78);
float2 rot=float2(Ctr.x*cos(a)-Ctr.y*sin(a),Ctr.x*sin(a)+Ctr.y*cos(a));
float3 q=(P-Ctr)*smoothstep(.0,.37,t)+float3(rot,Ctr.z);
float2 outward=normalize(rot+float2(.002,.002));
q.xy+=outward*(35.*k+29.*sin(s*3.14159265));
q.z=Ctr.z*s+(P.z-Ctr.z)*smoothstep(.0,.37,t)+sin(s*3.14159265)*22.-k*6.;
float swing=max(t-1.23,0.);
q.xy+=float2(outward.y,-outward.x)*sin(swing*14.)*exp(-5.5*swing)*2.9;
return t>2.5 ? float3(0.,0.,0.) : q-P;

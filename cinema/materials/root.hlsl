// Unreal Engine Custom node from M_RootTree
float2 ID0=float2(0.,0.);float2 ID1=float2(1.,0.);
float3 P=Loc-float3(90.,-790.,0.);
if (Tsec>9.25) return float3(0.,0.,0.);
float t=Tsec-4.79;
float height=max(0.,t*87.);
if(ID0.x<.01){
 float z=max(P.z,0.);
 float open=smoothstep(-.01,17.,height-z);
 float thick=.58+.42*smoothstep(0.,1.25,t-.01149*z);
 float3 trunk=float3(P.xy*open*thick,min(P.z,height));
 return trunk-P;
}
float z0=ID0.x*100.;
float3 root=float3(0.,0.,z0);
float age=t-z0/87.-ID0.y;
if(age<0.)return root-P;
float3 axis=float3(normalize(ID1),0.);
float3 localV=P-root;
float rise=smoothstep(0.,.79+ID0.y*.54,age);
float unfold=smoothstep(.085,.78+ID0.y*.62,age);
float u=max(0.,age-.64-ID0.y*.62);
float sw=sin(u*12.6)*exp(-4.25*u)*(1.-smoothstep(.82,1.36,u));
float angle=(1.-unfold)*(1.25-.44*ID0.x/2.3)-.145*sw;
float horiz=dot(axis,localV);
float3 v=localV+axis*(horiz*(cos(angle)-1.)-localV.z*sin(angle));
v.z=horiz*sin(angle)+localV.z*cos(angle);
return root+v*rise-P;

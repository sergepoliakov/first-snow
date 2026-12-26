// Unreal Engine Custom node from M_ChipsWood
float age=Tsec-4.766-.17*ID1.x;
float3 p=Loc-float3(90,-790,0);
float2 v=float2(ID0.x,-ID0.y);
float h=110.+ID1.y*218.;
float t=max(.0,age);
float endt=h/490.;
float fly=min(t,endt);
float3 off=float3(v*(33.+81.*ID1.x)*fly,h*fly-490.*fly*fly);
float b=clamp(t-endt,0.,endt*.25);
off.z+=h*.25*b-490.*b*b;
off.xy+=v*33.*b;
return off-float3(0,0,age<0?5.:smoothstep(endt+.18,endt+.46,t)*4.);

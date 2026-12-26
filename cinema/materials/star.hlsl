// Unreal Engine Custom node from M_StarStar
float3 P=Loc-float3(90.,-790.,0.);
float t=Tsec-10.0;
float k=1.-smoothstep(0.,.98,t);
float a=k*5.6;
float2 rot=float2(P.x*cos(a)-P.y*sin(a),P.x*sin(a)+P.y*cos(a));
return float3(rot-P.xy,95.*k+sin(max(0.,t-.91)*17.)*exp(-7.*max(0.,t-.91))*6.);

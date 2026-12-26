// Unreal Engine Custom node from M_StarStar
float t=Tsec-14.812;
return .012+smoothstep(-.072,.071,t)*(.988+46.*exp(-max(0,t)*7.45));

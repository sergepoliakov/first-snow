// Unreal Engine Custom node from M_FilamentLight
float h=saturate((Loc.z-25.)/215.);
float t=Tsec-12.57-2.25*pow(h,.83)-.075*sin(Loc.x*.068+Loc.y*.05);
float k=smoothstep(-.047,.047,t);
return k*(1.+1.75*exp(-max(0,t)*5.2));

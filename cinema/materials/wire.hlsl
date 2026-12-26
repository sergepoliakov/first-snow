// Unreal Engine Custom node from M_FilamentLight
float z=Loc.z;
float k=1.-smoothstep(0.,.85,Tsec-8.68-.006*z);
float3 p=Loc-float3(90.,-790.,0.);
return float3(-p.xy*k,-(z+6.)*k);

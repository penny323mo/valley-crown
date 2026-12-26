/** Exact 4P authored 45-degree RTS camera physical invariant. Float32
 * normalization roundoff is allowed only within strict 1e-6 component and
 * orthonormality bounds; native/displayed full final view must remain EXACT
 * separately, and raw pan/zoom accepted independently. */
export function physicalCameraBasisInvariant(before,after){
 const tol=1e-6,root=Math.sqrt(.5),expected=[[root,0,root],[.5,root,-.5],[-.5,root,.5]],valid=a=>Array.isArray(a)&&a.length===3&&a.every(r=>Array.isArray(r)&&r.length===3&&r.every(Number.isFinite));
 if(!valid(before)||!valid(after))return {pass:false,reason:"actual camera 3x3 finite basis required",tolerance:tol};
 const dot=(a,b)=>a.reduce((n,v,i)=>n+v*b[i],0),delta=(a,b)=>Math.max(...a.flatMap((r,i)=>r.map((v,j)=>Math.abs(v-b[i][j])))),orth=a=>Math.max(...a.map(r=>Math.abs(Math.sqrt(dot(r,r))-1)),Math.abs(dot(a[0],a[1])),Math.abs(dot(a[0],a[2])),Math.abs(dot(a[1],a[2]))),det=a=>a[0][0]*(a[1][1]*a[2][2]-a[1][2]*a[2][1])-a[0][1]*(a[1][0]*a[2][2]-a[1][2]*a[2][0])+a[0][2]*(a[1][0]*a[2][1]-a[1][1]*a[2][0]);
 const out={tolerance:tol,maxComponentDelta:delta(before,after),beforeExpected45Delta:delta(before,expected),afterExpected45Delta:delta(after,expected),beforeOrthError:orth(before),afterOrthError:orth(after),beforeDeterminant:det(before),afterDeterminant:det(after)};
 out.pass=out.maxComponentDelta<=tol&&out.beforeExpected45Delta<=tol&&out.afterExpected45Delta<=tol&&out.beforeOrthError<=tol&&out.afterOrthError<=tol&&Math.abs(out.beforeDeterminant-1)<=2*tol&&Math.abs(out.afterDeterminant-1)<=2*tol;
 return out;
}

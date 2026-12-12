export function validRoom(token,now){
 if(!/^\d{13}-[a-f0-9]{32}$/.test(token))return false;
 const until=Number(token.split('-')[0]);
 return until>now&&until<=now+3660000
}
export function cleanSignal(raw){
 if(typeof raw!=='string'||raw.length>100)return;
 try{
  const x=JSON.parse(raw);
  if(Number.isInteger(x.emoji)&&x.emoji>=0&&x.emoji<4)return {emoji:x.emoji};
  if(typeof x.film==='string'&&/^[a-f0-9]{20}$/.test(x.film)&&Number.isInteger(x.at)&&x.at>=0&&x.at<=3600)return {film:x.film,at:x.at}
 }catch{}
}

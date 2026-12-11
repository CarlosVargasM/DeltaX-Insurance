// Illustrative indemnity under an explicitly selected linear deductible model.
import {label,number} from './csv.mjs';
export function evaluate(input){
 const seen=new Set();
 return input.map((r,i)=>{
  const plot=label(r,'parcela',i),period=label(r,'periodo',i),policy=label(r,'referencia_poliza',i),source=label(r,'evidencia',i),currency=label(r,'moneda',i);
  if(!['USD','DOP','PEN','PAB'].includes(currency))throw Error('Moneda inválida');
  const key=JSON.stringify([plot,period,policy]);if(seen.has(key))throw Error('Parcela y póliza duplicadas');seen.add(key);
  const area=number(r,'superficie_ha',i,{min:Number.EPSILON}),baseline=number(r,'rendimiento_base',i,{min:Number.EPSILON}),observed=number(r,'rendimiento_observado',i),price=number(r,'precio_kg',i),insured=number(r,'suma_asegurada',i),deductible=number(r,'deducible_pct_suma',i,{max:100}),limit=number(r,'limite_pago',i,{max:insured});
  const lossKg=Math.max(0,baseline-observed)*area,lossValue=lossKg*price,deductibleValue=insured*deductible/100,illustrativePayment=Math.min(limit,Math.max(0,lossValue-deductibleValue));
  return {plot,period,policy,source,currency,lossKg,lossValue,insured,deductibleValue,limit,illustrativePayment,uncoveredLoss:Math.max(0,lossValue-illustrativePayment)};
 });
}

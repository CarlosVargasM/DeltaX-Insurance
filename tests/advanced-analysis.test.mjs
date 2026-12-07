import test from 'node:test';
import assert from 'node:assert/strict';
import {evaluate} from '../advanced-analysis.mjs';
const r={parcela:'A',periodo:'2026',referencia_poliza:'fixture',evidencia:'fixture',moneda:'PEN',superficie_ha:'2',rendimiento_base:'1000',rendimiento_observado:'500',precio_kg:'2',suma_asegurada:'5000',deducible_pct_suma:'10',limite_pago:'1200'};
test('illustrative payment respects deductible and limit',()=>{const x=evaluate([r])[0];assert.equal(x.lossValue,2000);assert.equal(x.deductibleValue,500);assert.equal(x.illustrativePayment,1200);assert.equal(x.uncoveredLoss,800);assert.equal(evaluate([{...r,rendimiento_observado:'1200'}])[0].illustrativePayment,0);assert.throws(()=>evaluate([r,r]),/duplicadas/);});

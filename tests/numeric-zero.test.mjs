import test from 'node:test';import assert from 'node:assert/strict';import {evaluate} from '../advanced-analysis.mjs';
const row={parcela:'fixture',periodo:'2026',referencia_poliza:'fixture',evidencia:'fixture',moneda:'PAB',superficie_ha:2,rendimiento_base:1000,rendimiento_observado:0,precio_kg:2,suma_asegurada:5000,deducible_pct_suma:0,limite_pago:1200};
test('numeric zero accepted, full loss and limit',()=>{const r=evaluate([row])[0];assert.equal(r.lossKg,2000);assert.equal(r.lossValue,4000);assert.equal(r.illustrativePayment,1200);assert.equal(r.uncoveredLoss,2800)});
test('zero limit and no loss',()=>{assert.equal(evaluate([{...row,limite_pago:0}])[0].illustrativePayment,0);assert.equal(evaluate([{...row,rendimiento_observado:1000}])[0].lossValue,0)});

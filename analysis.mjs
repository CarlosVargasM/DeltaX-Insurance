import { number, label } from './csv.mjs';

export function analyze(input) {
    const claimed = new Set();
    const rows = input.map((row, i) => {
        const plot = label(row, 'parcela', i);
        if (claimed.has(plot)) throw new Error('Parcela repetida: ' + plot);
        claimed.add(plot);
        const area = number(row, 'superficie_ha', i, { min: Number.EPSILON });
        const expected = number(row, 'rendimiento_base', i, { min: Number.EPSILON });
        const actual = number(row, 'rendimiento_observado', i);
        const price = number(row, 'precio_kg', i);
        const evidence = label(row, 'evidencia', i);
        const loss = Math.max(0, expected - actual);
        return [plot, area, expected, actual, loss / expected * 100, loss * area, loss * area * price, evidence];
    });
    return {
        columns: ['Parcela', 'Superficie (ha)', 'Base (kg/ha)', 'Observado (kg/ha)', 'Pérdida (%)',
            'Pérdida (kg)', 'Pérdida económica estimada', 'Evidencia'],
        rows, summary: rows.length + ' parcelas evaluadas · requiere validación para decisiones de cobertura',
    };
}

# Insurance — fuentes institucionales y alcance

- [FAO, Insurance of crops in developing countries](https://www.fao.org/4/y5996e/y5996e03.htm): modalidades de cobertura, diferencia entre pérdida y disparador de seguro indexado, riesgo de base.
- [Banco Mundial, Disaster Risk Financing for Agriculture](https://documents1.worldbank.org/curated/en/099062025010593457/pdf/P176613-6407ea93-77e4-4980-a678-665ea5584574.pdf): referencia para evaluación de contratos indexados; no implementada.
- [FAO/WDI, índice nacional de producción](https://data.worldbank.org/indicator/AG.PRD.CROP.XD): contexto, no evidencia de daño.

Motor DeltaX existente: pérdida kg = max(0, rendimiento base - observado) × área; pérdida monetaria = pérdida kg × precio; pago ilustrativo = min(límite, max(0, pérdida - suma asegurada × deducible/100)); brecha = pérdida - pago. Esta es una hipótesis contractual explícita, no fórmula universal FAO. Diferenciar datos declarados, escenario y evidencia verificada. Pendientes: conexión de registros reales de parcela, términos de pólizas y validación pericial; no se presenta como indemnización aprobada.

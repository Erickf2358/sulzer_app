/** Paleta tomada del reporte Power BI de referencia. */
export const COLORES = {
  planVerde: '#70AD47',
  realAzul: '#1F3864',
  ocre: '#BF8F00',
  encabezadoTabla: '#1F3864',
  fondoPlan: '#E2EFDA',
  fondoReal: '#FFFFFF',
  fondoFcst: '#DDEBF7',
  fondoVerdeClaro: '#C6E0B4',
  fondoAzulClaro: '#BDD7EE',
  fondoOcreClaro: '#E3D5A8',
}

/** Color por zona (prefijo del WBS PARENT NAME, ej. 'Z.FDO'). */
export const COLOR_ZONA: Record<string, string> = {
  'Z.FDO': '#70AD47',
  'Z.FLSH': '#1F3864',
  'Z.HVG': '#BF8F00',
  'Z.LVG': '#8B3A3A',
  'Z.RCR': '#5B9BD5',
}

export function colorDeZona(nombre: string): string {
  const prefijo = nombre.split(' ')[0]
  return COLOR_ZONA[prefijo] ?? '#9CA3AF'
}

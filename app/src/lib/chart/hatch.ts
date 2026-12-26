/** The hatching that marks systematic estimates and unobserved modes, in device pixels. */
export function createHatch(ctx: CanvasRenderingContext2D, dpr: number): CanvasPattern | null {
	const size = Math.round(7 * dpr);
	const c = document.createElement('canvas');
	c.width = c.height = size;
	const g = c.getContext('2d')!;
	g.strokeStyle = 'rgba(0,0,0,0.55)';
	g.lineWidth = Math.max(1, dpr);
	g.beginPath();
	for (const o of [-size, 0, size]) {
		g.moveTo(o, size);
		g.lineTo(o + size, 0);
	}
	g.stroke();
	return ctx.createPattern(c, 'repeat');
}

import { asset } from '$app/paths';
import type { SourceInfo } from '#lib/data/types.ts';
import type { PageLoad } from './$types';

// Unlike the chart, the front page is mostly text, so it is rendered into the HTML.
export const ssr = true;

export const load: PageLoad = async ({ fetch }) => {
	const r = await fetch(asset('data/sources.json'));
	if (!r.ok) throw new Error(`data/sources.json: HTTP ${r.status}`);
	return { sources: (await r.json()) as SourceInfo[] };
};

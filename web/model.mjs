export function change(first, second) {
  return typeof first === 'number' && typeof second === 'number' ? second - first : null;
}
export function display(value) {
  if (typeof value === 'number') return value.toLocaleString('en-CA');
  return ({ UR: 'Unable to report', TC: 'Temporarily closed', Blank: 'Blank in source' })[value] ?? 'Unavailable';
}

// Great-circle distance to a representative point, using Earth's mean radius.
export function distance(lat, lng, point) {
  const rad = Math.PI / 180;
  const a = Math.sin((point.lat-lat)*rad/2)**2 +
    Math.cos(lat*rad)*Math.cos(point.lat*rad)*Math.sin((point.lng-lng)*rad/2)**2;
  return 12742 * Math.asin(Math.sqrt(Math.min(1,a)));
}

export function nearest(lat, lng, points) {
  if (![lat,lng].every(Number.isFinite) || Math.abs(lat)>90 || Math.abs(lng)>180)
    throw new RangeError('Enter valid latitude and longitude.');
  return Object.entries(points).map(([name, group]) => {
    const [closest] = group.map(point => ({point, km:distance(lat,lng,point)})).sort((a,b)=>a.km-b.km);
    return {name, combined:group.length>1, ...closest};
  }).sort((a,b)=>a.km-b.km || a.name.localeCompare(b.name,'en-CA'));
}

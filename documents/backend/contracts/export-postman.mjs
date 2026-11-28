import { readFileSync, writeFileSync } from 'node:fs';

const root = new URL('./', import.meta.url);
const spec = JSON.parse(readFileSync(new URL('openapi.json', root), 'utf8'));
const resolve = value => value?.$ref ? resolve(value.$ref.slice(2).split('/').reduce((v, key) => v[key], spec)) : value;
const variables = { baseUrl: 'http://localhost:8082', email: '', password: '', accessToken: '', refreshToken: '',
  walletId: '', savingsWalletId: '', transactionId: '', goalId: '', version: '0', month: '2026-11', today: '2026-11-28', deadline: '2027-11-28', idempotencyKey: '' };
function template(value, key = '') {
  if (Array.isArray(value)) return value.map(x => template(x));
  if (value && typeof value === 'object') return Object.fromEntries(Object.entries(value).map(([k,v]) => [k,template(v,k)]));
  const fields = { email:'email', password:'password', refreshToken:'refreshToken', walletId:'walletId', sourceWalletId:'walletId', destinationWalletId:'savingsWalletId', occurredOn:'today', deadline:'deadline' };
  if (fields[key]) return `{{${fields[key]}}}`;
  return value;
}
const folders = new Map();
for (const [path, methods] of Object.entries(spec.paths)) for (const [method, op] of Object.entries(methods)) {
  if (!['get','post','patch','delete','put'].includes(method)) continue;
  const group = op.tags?.[0] ?? 'API';
  if (!folders.has(group)) folders.set(group, { name: group, item: [] });
  let route = path.replace('{id}', `{{${path.includes('/wallets/') ? 'walletId' : path.includes('/transactions/') ? 'transactionId' : 'goalId'}}}`);
  const header = [{ key:'Accept', value:'application/json' }];
  if ((op.security ?? spec.security ?? []).length) header.push({ key:'Authorization',value:'Bearer {{accessToken}}' });
  const query = [];
  for (const raw of op.parameters ?? []) {
    const param = resolve(raw);
    if (param.in === 'header' && param.name === 'Idempotency-Key') header.push({key:param.name,value:'{{idempotencyKey}}'});
    if (param.in === 'query' && param.required) query.push(`${param.name}={{${param.name}}}`);
  }
  if (query.length) route += '?' + query.join('&');
  const request = { method:method.toUpperCase(), header, url:'{{baseUrl}}'+route,
    description:`${op.summary ?? op.operationId}\n${op.description ?? ''}\nDemo requests only. Select and run individually. Use a fresh UUID v4 for each NEW create action, preserve the key on retries. Never export populated credentials/tokens.` };
  const body = resolve(op.requestBody);
  if (body?.content?.['application/json']) {
    const content = body.content['application/json'];
    let example = content.example ?? resolve(content.schema)?.example;
    if (example === undefined && content.examples) example = Object.values(content.examples)[0]?.value;
    if (example === undefined) throw new Error(`No request example: ${op.operationId}`);
    example = template(example);
    if (op.operationId === 'createGoal') example.walletId = '{{savingsWalletId}}';
    const raw = JSON.stringify(example,null,2).replace(/"version":\s*\d+/g, '"version": {{version}}');
    request.body = {mode:'raw',raw,options:{raw:{language:'json'}}};
    header.push({key:'Content-Type',value:'application/json'});
  } else if (body?.content?.['multipart/form-data']) {
    request.body = {mode:'formdata',formdata:[{key:'audio',type:'file',src:''}, {key:'walletId',type:'text',value:'{{walletId}}',disabled:true}]};
  }
  folders.get(group).item.push({ name:`${method.toUpperCase()} ${path} — ${op.operationId}`, request, response:[] });
}
const collection = { info:{name:'DACN2 backend demo — contract '+spec.info.version,
  description:'T11 handoff, 31 requests. Credentials/tokens intentionally empty. Set collection variables locally; never export populated secrets. Run the Python demo smoke for the complete automated scenario. Public deployment and Android are separate acceptance checks.',
  schema:'https://schema.getpostman.com/json/collection/v2.1.0/collection.json'},
  variable:Object.entries(variables).map(([key,value])=>({key,value,type:'string'})),item:[...folders.values()] };
const count = collection.item.reduce((sum,folder)=>sum+folder.item.length,0);
if (count !== 31) throw new Error(`Unexpected operation count: ${count}`);
writeFileSync(new URL('../../../backend_app/backend.postman_collection.json',root),JSON.stringify(collection,null,2)+'\n');
console.log(`Exported ${count} requests without credentials or tokens.`);

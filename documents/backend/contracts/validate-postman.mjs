import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import SwaggerParser from '@apidevtools/swagger-parser';
import Ajv from 'ajv';
import addFormats from 'ajv-formats';

const root = new URL('./', import.meta.url);
const spec = await SwaggerParser.dereference(JSON.parse(readFileSync(new URL('openapi.json',root),'utf8')), {resolve:{external:false}});
const collection = JSON.parse(readFileSync(new URL('../../../backend_app/backend.postman_collection.json',root),'utf8'));
const values = Object.fromEntries(collection.variable.map(v=>[v.key,v.value]));
for (const key of ['email','password','accessToken','refreshToken']) assert.equal(values[key],'',`Export must not contain ${key}`);
Object.assign(values,{email:'fixture@example.test',password:'Fixture-password-1234',accessToken:'redacted-fixture',refreshToken:'redacted-fixture',walletId:'1',savingsWalletId:'2',goalId:'1',transactionId:'1',version:'0',idempotencyKey:'58dfd727-51a3-48cb-8935-cf325510ea16'});
const expand = text => text.replace(/\{\{([A-Za-z]+)\}\}/g,(_,name)=>{assert(name in values,`Unknown variable ${name}`);return values[name];});
const ajv = new Ajv({strict:false,allErrors:true}); addFormats(ajv);
const actual = collection.item.flatMap(folder=>folder.item);
let count=0;
for (const [path,methods] of Object.entries(spec.paths)) for (const [method,operation] of Object.entries(methods)) {
  if (!operation?.operationId) continue;
  const item=actual.find(x=>x.name.endsWith(' — '+operation.operationId)); assert(item,operation.operationId);
  const request=item.request; assert.equal(request.method,method.toUpperCase());
  const url=new URL(expand(request.url));
  assert.equal(url.pathname,path.replace('{id}','1'));
  for (const parameter of operation.parameters??[]) if(parameter.required) {
    if(parameter.in==='query') assert(url.searchParams.has(parameter.name),`Missing query ${parameter.name}`);
    if(parameter.in==='header') assert(request.header.some(h=>h.key===parameter.name),`Missing header ${parameter.name}`);
  }
  assert.equal(request.header.some(h=>h.key==='Authorization'),Boolean((operation.security??spec.security??[]).length));
  const body=operation.requestBody;
  if(body?.content?.['application/json']) {
    const check=ajv.compile(body.content['application/json'].schema);
    assert(check(JSON.parse(expand(request.body.raw))),`${operation.operationId}: ${ajv.errorsText(check.errors)}`);
  }
  if(body?.content?.['multipart/form-data']) assert(request.body.formdata.some(p=>p.key==='audio'&&p.type==='file'));
  count++;
}
assert.equal(actual.length,count);assert.equal(count,31);
console.log('PASS: 31 Postman requests cover contract paths/methods/security/required parameters; expanded JSON bodies match schemas; no exported credentials/tokens. Not a Postman UI run.');

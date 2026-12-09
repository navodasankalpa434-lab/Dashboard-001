import os, uuid, sqlite3, secrets
from contextlib import closing
from datetime import datetime
from flask import Flask, request, jsonify, Response
from werkzeug.security import generate_password_hash, check_password_hash

BASE = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.environ.get('DB_PATH', os.path.join(BASE, 'dashboard.db'))
app = Flask(__name__)

DEFAULT_PRICES = {'1 Day': 100, '2 Days': 155, '3 Days': 200, '7 Days': 450,
                  '14 Days': 800, '30 Days': 1600, 'Lifetime': 4000}
PRODUCTS = ['Free Fire Panel', 'Free Fire Tool', 'Premium Access']
DURATIONS = list(DEFAULT_PRICES)

DEFAULT_ADMIN_USER = '-@ShadowXcheatZz'
DEFAULT_ADMIN_PASS_HASH = 'scrypt:32768:8:1$ytqB0bcD1xPR0h7B$e3a7b965a93336ad98c1cd807ee87e7d4849b26a3b9ed9c71edabf4c36bd746b820030bed5216cb371ffd6e05ef39d18f105016ccd2f05c8c104683d31b7ac14'

INDEX_HTML = '<!doctype html>\n<html lang="en">\n<head>\n<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">\n<title>ShadowXcheatZz | Reseller Portal</title>\n<style>\n:root{--bg:#10091d;--panel:#09070f;--line:#49315f;--purple:#8b36df;--purple2:#bb65ed;--gold:#d8b65b;--muted:#a99bb8;--white:#f4eafa;--green:#57d69a;--red:#ff6b83}*{box-sizing:border-box}body{margin:0;background:radial-gradient(ellipse at 50% 0%,#32134e 0,#170d29 45%,#0c0715 100%);color:var(--white);font-family:Arial,sans-serif;min-height:100vh}.wrap{max-width:1500px;margin:auto;padding:18px 22px 34px}header{display:flex;align-items:center;justify-content:space-between;gap:18px;border:1px solid #67417f;border-radius:20px;padding:20px;background:#08050edb}.eyebrow{font-size:11px;letter-spacing:4px;font-weight:800;color:#cbb4db;margin-bottom:9px}.brand{font-size:clamp(24px,3.3vw,39px);font-weight:800}.brand span{color:#c37af0}.headright{display:flex;align-items:center;gap:10px;flex-wrap:wrap}.pill,.btn{border:1px solid #69438a;border-radius:28px;padding:12px 17px;background:#120b1c;color:#f6eaff;font-weight:700}.btn{cursor:pointer}.btn:hover{filter:brightness(1.2)}.btn.primary{background:linear-gradient(110deg,#6422ad,#b34bd4);border:0}.btn.gold{border-color:var(--gold);color:#f4d989}.btn.danger{border-color:#8b4056;color:#ff9aab}nav{display:flex;gap:7px;overflow:auto;margin:25px 0;padding:9px;border:1px solid #503365;border-radius:18px;background:#08060c}nav button{white-space:nowrap;background:transparent;border:1px solid transparent;color:#b8a9c2;padding:13px 16px;border-radius:12px;font-weight:800;cursor:pointer}nav button.active{border-color:var(--gold);background:#33203f;color:#fff1bd}.grid{display:grid;grid-template-columns:1fr 1fr;gap:22px}.panel{background:linear-gradient(145deg,#0c0818f7,#110a1bf5);border:1px solid #5a3a70;border-radius:20px;padding:22px;min-width:0}.panel h2{font-size:19px;margin:0 0 22px}.field{margin-bottom:16px}.field label{display:block;color:#b8a9c2;margin-bottom:8px;font-size:14px}.field input,.field select,.field textarea{width:100%;background:#030207;border:1px solid #382447;color:#f7edff;padding:14px;border-radius:12px;outline:none;font-size:15px}.field textarea{min-height:110px;resize:vertical}.field input:focus,.field select:focus,.field textarea:focus{border-color:#a34be0}.wide{width:100%}.notice{padding:12px 14px;border:1px solid #4a3659;background:#1a1025;border-radius:12px;color:#cbb9d6;font-size:13px;line-height:1.5;margin:15px 0}.stats{display:grid;grid-template-columns:repeat(3,1fr);gap:12px;margin-bottom:22px}.stat{background:#100a18;border:1px solid #4d315f;border-radius:15px;padding:16px}.stat small{color:var(--muted)}.stat strong{display:block;font-size:25px;margin-top:8px}.tablewrap{overflow:auto}table{width:100%;border-collapse:collapse;min-width:500px}th,td{text-align:left;padding:12px 10px;border-bottom:1px solid #34243f;font-size:14px}th{color:#c9afd9;font-size:12px;letter-spacing:1px;text-transform:uppercase}.empty{text-align:center;color:var(--muted);padding:25px}.page{display:none}.page.active{display:block}.muted{color:var(--muted)}.tag{display:inline-block;padding:5px 9px;border-radius:20px;background:#263b31;color:#81e2b1;font-size:11px;font-weight:800}.toast{position:fixed;bottom:20px;left:50%;transform:translateX(-50%);background:#21132d;border:1px solid #8553a4;border-radius:12px;padding:13px 18px;display:none;z-index:9;max-width:90%;text-align:center}.toast.show{display:block}.login-screen{min-height:100vh;display:grid;place-items:center;padding:20px}.login-card{width:min(460px,100%);padding:30px 26px;background:linear-gradient(145deg,#180c28,#090610);border:1px solid #70428c;border-radius:22px;box-shadow:0 0 35px #8c36df30}.login-card h1{text-align:center;font-size:28px;margin:8px 0 25px}.login-card h1 span{display:block;color:#b45bea}.login-card .eyebrow{text-align:center}.login-card .btn{margin-top:5px}.login-hint{font-size:12px;color:#b7a8c2;line-height:1.5;margin-top:17px}.app{display:none}.mykeys-menu{display:none;position:absolute;right:22px;top:86px;width:min(460px,calc(100vw - 28px));max-height:70vh;overflow:auto;z-index:20;background:#100a18;border:1px solid #8051a0;border-radius:16px;padding:18px;box-shadow:0 16px 45px #000b}.mykeys-menu.open{display:block}.mykeys-head{display:flex;align-items:center;justify-content:space-between;gap:10px;margin-bottom:12px}.mykeys-row{display:flex;align-items:center;justify-content:space-between;gap:10px;padding:10px 0;border-bottom:1px solid #34243f}.mykeys-row:last-child{border-bottom:0}.mykeys-value{min-width:0;overflow-wrap:anywhere;font-family:monospace;font-size:13px}.mykeys-actions{display:flex;gap:8px;flex-shrink:0}.mykeys-actions .btn{padding:8px 11px;font-size:12px}.mykeys-empty{color:var(--muted);padding:18px 4px;text-align:center}footer{text-align:center;color:#82718f;font-size:12px;margin-top:28px}@media(max-width:850px){.grid{grid-template-columns:1fr}.wrap{padding:12px}.stats{grid-template-columns:1fr 1fr}header{align-items:flex-start;flex-direction:column}.headright{width:100%}.headright>*{flex:1;text-align:center}}@media(max-width:480px){.stats{grid-template-columns:1fr}.panel{padding:17px}}\n</style></head>\n<body>\n<section class="login-screen" id="loginScreen"><div class="login-card"><div class="eyebrow">FREE FIRE • RESELLER PORTAL</div><h1>RESELLER DASHBOARD <span>LOGIN</span></h1><form id="loginForm"><div class="field"><label>Username</label><input id="loginName" autocomplete="username" required placeholder="Username"></div><div class="field"><label>Password</label><input id="loginPass" type="password" autocomplete="current-password" required placeholder="Password"></div><button class="btn primary wide" type="submit">SIGN IN →</button></form><div class="login-hint"><a href="https://wa.me/94763819051" target="_blank" rel="noopener" style="color:#ff2d3d;font-weight:700;text-decoration:none">ShadowXcheatZz</a></div></div></section>\n<div class="app" id="app"><div class="wrap"><header><div><div class="eyebrow">FREE FIRE • RESELLER PORTAL</div><div class="brand">ShadowXcheatZz <span>Dashboard</span></div></div><div class="headright"><div class="pill" id="balancePill">Balance: <b id="balance">0</b> coins</div><div class="pill">Signed in: <b id="signedUser"></b></div><button class="btn" id="myKeysSettingsBtn" type="button" onclick="toggleMyKeysMenu()">⚙ My Keys</button><button class="btn" onclick="logout()">Logout</button></div></header>\n<div class="mykeys-menu" id="myKeysMenu">\n <div class="mykeys-head"><b>My keys</b><div class="mykeys-actions"><button class="btn primary" type="button" onclick="copyAllMyKeys()">Copy all</button><button class="btn" type="button" onclick="toggleMyKeysMenu(false)">✕</button></div></div>\n <div id="myKeysDropdownList"></div>\n</div>\n<nav id="nav"><button class="active" data-page="generator">KEY GENERATOR</button><button data-page="keys">LICENSE KEYS</button><button data-page="stock" class="admin-only">MY INVENTORY</button><button data-page="admin" class="admin-only">ADMIN PANEL</button></nav>\n<section class="page active" id="generator"><div class="grid"><div class="panel"><h2>Key Generator</h2><div class="field"><label>Product</label><select id="product"><option>Free Fire Panel</option><option>Free Fire Tool</option><option>Premium Access</option></select></div><div class="field"><label>Subscription type</label><select id="duration"><option>1 Day</option><option>2 Days</option><option>3 Days</option><option>7 Days</option><option>14 Days</option><option>30 Days</option><option>Lifetime</option></select></div><div class="field"><label>Quantity</label><input id="quantity" type="number" min="1" max="20" value="1"></div><div class="notice" id="priceNotice">Price: —</div><button class="btn primary wide" onclick="assignKeys()">Assign Available Keys</button><div class="notice">Keys are assigned from inventory uploaded by the administrator. Coins are deducted using your individual price.</div><div id="assignResult" class="notice" style="display:none"></div></div><div class="panel"><h2>Account Information</h2><div class="stats" style="grid-template-columns:1fr"><div class="stat"><small>Your coin balance</small><strong id="resellerBalance">0</strong></div><div class="stat"><small>Your assigned keys</small><strong id="myKeyCount">0</strong></div></div><p class="muted">If you need more coins or keys, contact your administrator.</p></div></div></section>\n<section class="page" id="keys"><div class="panel"><h2>My License Keys</h2><div class="tablewrap"><table><thead><tr><th>Product</th><th>Duration</th><th>License key</th><th>Assigned</th><th>Copy</th></tr></thead><tbody id="myKeys"></tbody></table></div></div></section>\n<section class="page" id="stock"><div class="stats"><div class="stat"><small>Total stock</small><strong id="totalStock">0</strong></div><div class="stat"><small>Assigned keys</small><strong id="assignedStock">0</strong></div><div class="stat"><small>Available keys</small><strong id="availableStock">0</strong></div></div><div class="grid"><div class="panel"><h2>Manual Inventory Entry</h2><div class="field"><label>Product</label><select id="stockProduct"><option>Free Fire Panel</option><option>Free Fire Tool</option><option>Premium Access</option></select></div><div class="field"><label>Subscription</label><select id="stockDuration"><option>1 Day</option><option>2 Days</option><option>3 Days</option><option>7 Days</option><option>14 Days</option><option>30 Days</option><option>Lifetime</option></select></div><div class="field"><label>Paste existing keys (one per line)</label><textarea id="stockInput" placeholder="Paste keys here, one per line"></textarea></div><button class="btn gold wide" onclick="addStock()">＋ Add Keys to Inventory</button></div><div class="panel"><h2>Inventory Overview</h2><div class="tablewrap"><table><thead><tr><th>Product</th><th>Duration</th><th>Available</th></tr></thead><tbody id="stockRows"></tbody></table></div></div></div></section>\n<section class="page" id="admin"><div class="stats"><div class="stat"><small>Reseller accounts</small><strong id="resellerCount">0</strong></div><div class="stat"><small>Total reseller coins</small><strong id="resellerCoins">0</strong></div><div class="stat"><small>Available key stock</small><strong id="adminStockCount">0</strong></div></div><div class="grid"><div class="panel"><h2>＋ Create Reseller Login</h2><div class="field"><label>Reseller username</label><input id="newResellerName" placeholder="Enter username"></div><div class="field"><label>Temporary password</label><input id="newResellerPass" type="text" placeholder="Create password"></div><div class="field"><label>Starting coin balance</label><input id="newResellerCoins" type="number" min="0" value="0"></div><button class="btn primary wide" onclick="createReseller()">Create Reseller Login</button><div class="notice">The reseller can sign in using the username and password you create here.</div></div><div class="panel"><h2>Individual Reseller Pricing</h2><div class="field"><label>Select reseller</label><select id="priceReseller"><option value="">Select reseller</option></select></div><div class="field"><label>Product</label><select id="priceProduct"><option>Free Fire Panel</option><option>Free Fire Tool</option><option>Premium Access</option></select></div><div class="field"><label>Subscription</label><select id="priceDurationAdmin"><option>1 Day</option><option>2 Days</option><option>3 Days</option><option>7 Days</option><option>14 Days</option><option>30 Days</option><option>Lifetime</option></select></div><div class="field"><label>Price (coins)</label><input id="priceAmount" type="number" min="0" placeholder="Enter individual price"></div><button class="btn gold wide" onclick="saveIndividualPrice()">Save Reseller Price</button><div class="notice" id="priceList">Select a reseller to view their prices.</div></div><div class="panel"><h2>Manage Reseller Accounts</h2><div class="tablewrap"><table><thead><tr><th>Username</th><th>Coins</th><th>Action</th></tr></thead><tbody id="resellerRows"></tbody></table></div></div><div class="panel"><h2>Add / Remove Reseller Coins</h2><div class="field"><label>Select reseller</label><select id="coinReseller"><option value="">Select reseller</option></select></div><div class="field"><label>Coin amount</label><input id="coinAmount" type="number" min="1" placeholder="Amount"></div><div class="headright"><button class="btn primary" onclick="changeCoins(\'add\')">＋ Add Coins</button><button class="btn danger" onclick="changeCoins(\'remove\')">－ Remove Coins</button></div></div></div></section>\n<footer>SHADOWXCHEATZZ • RESELLER DASHBOARD</footer></div></div><div class="toast" id="toast"></div>\n<script>\nconst $=id=>document.getElementById(id);\nlet token=\'\', S=null, current=null;\nfunction safe(s){return String(s).replace(/[&<>"\']/g,c=>({\'&\':\'&amp;\',\'<\':\'&lt;\',\'>\':\'&gt;\',\'"\':\'&quot;\',"\'":\'&#39;\'}[c]))}\nfunction toast(s){const t=$(\'toast\');t.textContent=s;t.classList.add(\'show\');setTimeout(()=>t.classList.remove(\'show\'),2600)}\nasync function api(path,body,method){\n  const opts={method:method||(body!==undefined?\'POST\':\'GET\'),headers:{\'Content-Type\':\'application/json\',\'X-Token\':token}};\n  if(body!==undefined)opts.body=JSON.stringify(body);\n  let r;\n  try{r=await fetch(path,opts)}catch(e){return {ok:false,status:0,data:{error:\'Network error. Try again.\'}}}\n  let data={}; try{data=await r.json()}catch(e){}\n  return {ok:r.ok,status:r.status,data};\n}\nfunction showPage(id){\n  document.querySelectorAll(\'#nav button\').forEach(b=>b.classList.toggle(\'active\',b.dataset.page===id));\n  document.querySelectorAll(\'.page\').forEach(p=>p.classList.toggle(\'active\',p.id===id));\n}\ndocument.querySelectorAll(\'#nav button\').forEach(b=>b.addEventListener(\'click\',()=>showPage(b.dataset.page)));\n\n$(\'loginForm\').addEventListener(\'submit\',async e=>{\n  e.preventDefault();\n  const r=await api(\'/api/login\',{name:$(\'loginName\').value.trim(),pass:$(\'loginPass\').value});\n  if(!r.ok)return toast(r.data.error||\'Incorrect username or password.\');\n  token=r.data.token;current={role:r.data.role,name:r.data.name};\n  $(\'loginPass\').value=\'\';\n  $(\'loginScreen\').style.display=\'none\';$(\'app\').style.display=\'block\';\n  $(\'signedUser\').textContent=current.name;\n  $(\'myKeysSettingsBtn\').style.display=current.role===\'reseller\'?\'\':\'none\';\n  $(\'myKeysMenu\').classList.remove(\'open\');\n  document.querySelectorAll(\'.admin-only\').forEach(x=>x.style.display=current.role===\'admin\'?\'\':\'none\');\n  $(\'balancePill\').style.display=current.role===\'admin\'?\'none\':\'block\';\n  showPage(\'generator\');\n  await refresh();\n});\nasync function logout(){\n  await api(\'/api/logout\',{});\n  token=\'\';current=null;S=null;\n  $(\'myKeysMenu\').classList.remove(\'open\');\n  $(\'app\').style.display=\'none\';$(\'loginScreen\').style.display=\'grid\';$(\'loginPass\').value=\'\';\n}\nasync function refresh(){\n  const r=await api(\'/api/state\');\n  if(r.status===401){toast(\'Session ended. Please sign in again.\');return logout()}\n  if(!r.ok)return toast(r.data.error||\'Could not load data.\');\n  S=r.data;render();\n  if($(\'myKeysMenu\').classList.contains(\'open\'))renderMyKeysDropdown();\n}\n\nfunction priceFor(prices,product,duration){\n  const v=(prices||{})[product+\'|\'+duration];\n  return Number(v!==undefined?v:(S.defaults[duration]??0));\n}\nfunction updatePriceNotice(){\n  if(!S||!current)return;\n  const product=$(\'product\').value,duration=$(\'duration\').value;\n  $(\'priceNotice\').textContent=current.role===\'admin\'?\'Admin account — key assignment is disabled.\':\'Price per key: \'+priceFor(S.prices,product,duration)+\' coins\';\n}\n$(\'product\').addEventListener(\'change\',updatePriceNotice);\n$(\'duration\').addEventListener(\'change\',updatePriceNotice);\n\nasync function addStock(){\n  const keys=$(\'stockInput\').value.split(/\\r?\\n/).map(x=>x.trim()).filter(Boolean);\n  const r=await api(\'/api/stock\',{product:$(\'stockProduct\').value,duration:$(\'stockDuration\').value,keys});\n  if(!r.ok)return toast(r.data.error||\'Could not add keys.\');\n  $(\'stockInput\').value=\'\';toast(r.data.added+\' key(s) added.\');await refresh();\n}\nasync function assignKeys(){\n  if(current?.role!==\'reseller\')return toast(\'Only reseller accounts can assign keys.\');\n  const qty=Math.max(1,Math.min(20,Number($(\'quantity\').value)||1));\n  const r=await api(\'/api/assign\',{product:$(\'product\').value,duration:$(\'duration\').value,qty});\n  if(!r.ok)return toast(r.data.error||\'Could not assign keys.\');\n  const out=$(\'assignResult\');out.style.display=\'block\';\n  out.innerHTML=\'<b>Assigned keys</b><br>\'+r.data.keys.map(k=>\'<div style="padding:8px 0;overflow-wrap:anywhere">\'+safe(k)+\'</div>\').join(\'\')+\'<b>Coins deducted: \'+r.data.total+\'</b>\';\n  toast(r.data.keys.length+\' key(s) assigned.\');await refresh();\n}\n\nfunction toggleMyKeysMenu(force){\n  const menu=$(\'myKeysMenu\');\n  const open=typeof force===\'boolean\'?force:!menu.classList.contains(\'open\');\n  if(open)renderMyKeysDropdown();\n  menu.classList.toggle(\'open\',open);\n}\nfunction renderMyKeysDropdown(){\n  const list=$(\'myKeysDropdownList\'),keys=(S&&S.myKeys)||[];\n  if(!keys.length){list.innerHTML=\'<div class="mykeys-empty">No keys have been assigned to this login yet.</div>\';return}\n  list.innerHTML=keys.map((x,i)=>\'<div class="mykeys-row"><div><div class="mykeys-value">\'+safe(x.key)+\'</div><small class="muted">\'+safe(x.product)+\' · \'+safe(x.duration)+\'</small></div><div class="mykeys-actions"><button class="btn" type="button" onclick="copyOneMyKey(\'+i+\')">Copy</button></div></div>\').join(\'\');\n}\nasync function copyTextValue(value){\n  try{\n    if(navigator.clipboard&&window.isSecureContext){await navigator.clipboard.writeText(value);toast(\'Copied to clipboard.\')}\n    else{const a=document.createElement(\'textarea\');a.value=value;a.style.position=\'fixed\';a.style.opacity=\'0\';document.body.appendChild(a);a.select();const ok=document.execCommand(\'copy\');a.remove();toast(ok?\'Copied to clipboard.\':\'Copy unavailable — copy manually.\')}\n  }catch(e){toast(\'Copy unavailable — please copy manually.\')}\n}\nfunction copyOneMyKey(i){const x=((S&&S.myKeys)||[])[i];if(x)copyTextValue(x.key)}\nfunction copyAllMyKeys(){const keys=(S&&S.myKeys)||[];if(!keys.length)return toast(\'You have no assigned keys yet.\');copyTextValue(keys.map(x=>x.key).join(\'\\n\'))}\n$(\'myKeys\').addEventListener(\'click\',e=>{const b=e.target.closest(\'[data-copy]\');if(b&&S)copyTextValue(S.myKeys[+b.dataset.copy].key)});\n\nasync function createReseller(){\n  const name=$(\'newResellerName\').value.trim();\n  const r=await api(\'/api/resellers\',{name,pass:$(\'newResellerPass\').value,coins:$(\'newResellerCoins\').value});\n  if(!r.ok)return toast(r.data.error||\'Could not create reseller.\');\n  $(\'newResellerName\').value=\'\';$(\'newResellerPass\').value=\'\';$(\'newResellerCoins\').value=\'0\';\n  toast(\'Reseller login created: \'+name);await refresh();\n}\nasync function saveIndividualPrice(){\n  const reseller=$(\'priceReseller\').value;\n  const r=await api(\'/api/prices\',{reseller,product:$(\'priceProduct\').value,duration:$(\'priceDurationAdmin\').value,amount:$(\'priceAmount\').value});\n  if(!r.ok)return toast(r.data.error||\'Could not save price.\');\n  toast(\'Individual price saved for \'+reseller);await refresh();\n}\nfunction renderPriceList(){\n  if(!S||S.role!==\'admin\')return;\n  const r=(S.resellers||[]).find(x=>x.name===$(\'priceReseller\').value),el=$(\'priceList\');\n  if(!r){el.textContent=\'Select a reseller to view their prices.\';return}\n  el.innerHTML=\'<b>\'+safe(r.name)+\' — individual prices</b><br>\'+S.products.map(p=>\'<div style="margin-top:9px"><b>\'+safe(p)+\'</b><br>\'+S.durations.map(d=>safe(d)+\': \'+priceFor(r.prices,p,d)+\' coins\'+(r.prices[p+\'|\'+d]!==undefined?\' (custom)\':\' (default)\')).join(\' · \')+\'</div>\').join(\'\');\n}\n$(\'priceReseller\').addEventListener(\'change\',renderPriceList);\n\nasync function changeCoins(mode){\n  const reseller=$(\'coinReseller\').value,amount=$(\'coinAmount\').value;\n  const r=await api(\'/api/coins\',{reseller,amount,mode});\n  if(!r.ok)return toast(r.data.error||\'Could not update balance.\');\n  $(\'coinAmount\').value=\'\';toast(\'Reseller balance updated.\');await refresh();\n}\nfunction deleteResellerByIndex(i){const x=S.resellers[i];if(x)deleteReseller(x.name)}\nasync function deleteReseller(name){\n  if(!confirm(\'Delete reseller \'+name+\'?\'))return;\n  const r=await api(\'/api/resellers/\'+encodeURIComponent(name),undefined,\'DELETE\');\n  if(!r.ok)return toast(r.data.error||\'Could not delete.\');\n  toast(\'Reseller deleted.\');await refresh();\n}\n\nfunction render(){\n  if(!S||!current)return;\n  const isAdmin=S.role===\'admin\';\n  $(\'balance\').textContent=isAdmin?0:S.coins;\n  $(\'resellerBalance\').textContent=isAdmin?\'—\':S.coins;\n  $(\'myKeyCount\').textContent=isAdmin?0:S.myKeys.length;\n  $(\'myKeys\').innerHTML=S.myKeys.length\n    ?S.myKeys.map((x,i)=>\'<tr><td>\'+safe(x.product)+\'</td><td>\'+safe(x.duration)+\'</td><td class="mono">\'+safe(x.key)+\'</td><td>\'+safe(x.owner||\'—\')+\'</td><td><button class="btn" type="button" data-copy="\'+i+\'">Copy</button></td></tr>\').join(\'\')\n    :\'<tr><td colspan="5" class="empty">No keys assigned yet.</td></tr>\';\n  if(isAdmin){\n    $(\'totalStock\').textContent=S.inventoryTotal+S.assignedTotal;\n    $(\'assignedStock\').textContent=S.assignedTotal;\n    $(\'availableStock\').textContent=S.inventoryTotal;\n    $(\'stockRows\').innerHTML=S.inventory.length\n      ?S.inventory.map(g=>\'<tr><td>\'+safe(g.product)+\'</td><td>\'+safe(g.duration)+\'</td><td>\'+g.count+\'</td></tr>\').join(\'\')\n      :\'<tr><td colspan="3" class="empty">No inventory added.</td></tr>\';\n    $(\'resellerCount\').textContent=S.resellers.length;\n    $(\'resellerCoins\').textContent=S.resellers.reduce((a,x)=>a+(Number(x.coins)||0),0);\n    $(\'adminStockCount\').textContent=S.inventoryTotal;\n    const opts=\'<option value="">Select reseller</option>\'+S.resellers.map(x=>\'<option value="\'+safe(x.name)+\'">\'+safe(x.name)+\'</option>\').join(\'\');\n    $(\'coinReseller\').innerHTML=opts;\n    const old=$(\'priceReseller\').value;\n    $(\'priceReseller\').innerHTML=opts;$(\'priceReseller\').value=old;\n    $(\'resellerRows\').innerHTML=S.resellers.length\n      ?S.resellers.map((x,i)=>\'<tr><td>\'+safe(x.name)+\'</td><td>\'+x.coins+\'</td><td><button class="btn danger" onclick="deleteResellerByIndex(\'+i+\')">Delete</button></td></tr>\').join(\'\')\n      :\'<tr><td colspan="3" class="empty">No reseller accounts created.</td></tr>\';\n  }\n  updatePriceNotice();renderPriceList();\n}\n\nroute_initial();\nfunction route_initial(){$(\'loginScreen\').style.display=\'grid\';$(\'app\').style.display=\'none\'}\n\n</script></body></html>\n'

def tx():
    c = sqlite3.connect(DB_PATH)
    c.row_factory = sqlite3.Row
    return closing(c)

def init_db():
    with tx() as c:
        c.executescript("""
        CREATE TABLE IF NOT EXISTS users(name TEXT PRIMARY KEY, pass TEXT, role TEXT, coins INTEGER DEFAULT 0);
        CREATE TABLE IF NOT EXISTS prices(reseller TEXT, product TEXT, duration TEXT, amount INTEGER,
            PRIMARY KEY(reseller, product, duration));
        CREATE TABLE IF NOT EXISTS inventory(id TEXT PRIMARY KEY, product TEXT, duration TEXT, key TEXT);
        CREATE TABLE IF NOT EXISTS assigned(id TEXT PRIMARY KEY, product TEXT, duration TEXT, key TEXT,
            owner TEXT, date TEXT);
        CREATE TABLE IF NOT EXISTS sessions(token TEXT PRIMARY KEY, name TEXT);
        """)
        admin_user = os.environ.get('ADMIN_USER', '').strip() or DEFAULT_ADMIN_USER
        env_pass = os.environ.get('ADMIN_PASS', '')
        admin_hash = generate_password_hash(env_pass) if env_pass else DEFAULT_ADMIN_PASS_HASH
        existing = c.execute("SELECT name FROM users WHERE role = 'admin'").fetchone()
        if existing:
            c.execute("UPDATE users SET name = ?, pass = ? WHERE role = 'admin'", (admin_user, admin_hash))
        else:
            c.execute('INSERT INTO users VALUES(?,?,?,?)', (admin_user, admin_hash, 'admin', 0))
        c.commit()

init_db()

def body():
    return request.get_json(silent=True) or {}

def current_user():
    t = request.headers.get('X-Token', '')
    if not t:
        return None
    with tx() as c:
        return c.execute('SELECT u.name, u.role FROM sessions s JOIN users u ON u.name = s.name '
                         'WHERE s.token = ?', (t,)).fetchone()

def need(role=None):
    u = current_user()
    if not u:
        return None, (jsonify({'error': 'Please sign in again.'}), 401)
    if role and u['role'] != role:
        return None, (jsonify({'error': 'Not allowed.'}), 403)
    return u, None

def price_for(c, reseller, product, duration):
    r = c.execute('SELECT amount FROM prices WHERE reseller=? AND product=? AND duration=?',
                  (reseller, product, duration)).fetchone()
    return r['amount'] if r else DEFAULT_PRICES.get(duration, 0)

def price_map(c, reseller):
    return {f"{p['product']}|{p['duration']}": p['amount'] for p in
            c.execute('SELECT product, duration, amount FROM prices WHERE reseller=?', (reseller,))}

@app.route('/')
def index():
    html = INDEX_HTML
    if html is None:
        with open(os.path.join(BASE, 'index.html'), encoding='utf-8') as f:
            html = f.read()
    return Response(html, mimetype='text/html')

@app.route('/api/login', methods=['POST'])
def login():
    d = body()
    name = (d.get('name') or '').strip()
    pw = d.get('pass') or ''
    with tx() as c:
        u = c.execute('SELECT * FROM users WHERE lower(name) = lower(?)', (name,)).fetchone()
        if not u or not check_password_hash(u['pass'], pw):
            return jsonify({'error': 'Incorrect username or password.'}), 401
        token = secrets.token_urlsafe(24)
        c.execute('INSERT INTO sessions VALUES(?,?)', (token, u['name']))
        c.commit()
    return jsonify({'token': token, 'name': u['name'], 'role': u['role']})

@app.route('/api/logout', methods=['POST'])
def logout():
    with tx() as c:
        c.execute('DELETE FROM sessions WHERE token = ?', (request.headers.get('X-Token', ''),))
        c.commit()
    return jsonify({'ok': True})

@app.route('/api/state')
def state():
    u, err = need()
    if err:
        return err
    with tx() as c:
        me = c.execute('SELECT * FROM users WHERE name = ?', (u['name'],)).fetchone()
        out = {'name': me['name'], 'role': me['role'], 'coins': me['coins'],
               'defaults': DEFAULT_PRICES, 'products': PRODUCTS, 'durations': DURATIONS}
        if me['role'] == 'reseller':
            out['prices'] = price_map(c, me['name'])
            out['myKeys'] = [dict(r) for r in c.execute(
                'SELECT product, duration, key, owner, date FROM assigned WHERE owner = ? ORDER BY rowid DESC',
                (me['name'],))]
        else:
            out['myKeys'] = [dict(r) for r in c.execute(
                'SELECT product, duration, key, owner, date FROM assigned ORDER BY rowid DESC')]
            out['inventory'] = [dict(r) for r in c.execute(
                'SELECT product, duration, COUNT(*) AS count FROM inventory GROUP BY product, duration')]
            out['inventoryTotal'] = c.execute('SELECT COUNT(*) n FROM inventory').fetchone()['n']
            out['assignedTotal'] = c.execute('SELECT COUNT(*) n FROM assigned').fetchone()['n']
            out['resellers'] = [{'name': r['name'], 'coins': r['coins'], 'prices': price_map(c, r['name'])}
                                for r in c.execute("SELECT name, coins FROM users WHERE role='reseller' ORDER BY rowid")]
    return jsonify(out)

@app.route('/api/stock', methods=['POST'])
def add_stock():
    u, err = need('admin')
    if err:
        return err
    d = body()
    if d.get('product') not in PRODUCTS or d.get('duration') not in DURATIONS:
        return jsonify({'error': 'Choose a valid product and duration.'}), 400
    lines = [k.strip() for k in (d.get('keys') or []) if k and str(k).strip()]
    if not lines:
        return jsonify({'error': 'Paste at least one existing key.'}), 400
    added = 0
    with tx() as c:
        seen = {r['key'].lower() for r in c.execute('SELECT key FROM inventory')}
        seen |= {r['key'].lower() for r in c.execute('SELECT key FROM assigned')}
        for key in lines:
            if key.lower() in seen:
                continue
            seen.add(key.lower())
            c.execute('INSERT INTO inventory VALUES(?,?,?,?)',
                      (uuid.uuid4().hex, d['product'], d['duration'], key))
            added += 1
        c.commit()
    return jsonify({'added': added})

@app.route('/api/assign', methods=['POST'])
def assign():
    u, err = need('reseller')
    if err:
        return err
    d = body()
    product, duration = d.get('product'), d.get('duration')
    if product not in PRODUCTS or duration not in DURATIONS:
        return jsonify({'error': 'Choose a valid product and duration.'}), 400
    try:
        qty = max(1, min(20, int(d.get('qty') or 1)))
    except (TypeError, ValueError):
        qty = 1
    with tx() as c:
        me = c.execute('SELECT * FROM users WHERE name = ?', (u['name'],)).fetchone()
        price = price_for(c, me['name'], product, duration)
        avail = c.execute('SELECT * FROM inventory WHERE product=? AND duration=? ORDER BY rowid',
                          (product, duration)).fetchall()
        if len(avail) < qty:
            return jsonify({'error': f'Not enough matching keys in stock. Available: {len(avail)}'}), 400
        total = price * qty
        if me['coins'] < total:
            return jsonify({'error': f'Insufficient coins. Required: {total}'}), 400
        now = datetime.now().strftime('%Y-%m-%d %H:%M')
        out = []
        for row in avail[:qty]:
            c.execute('INSERT INTO assigned VALUES(?,?,?,?,?,?)',
                      (uuid.uuid4().hex, row['product'], row['duration'], row['key'], me['name'], now))
            c.execute('DELETE FROM inventory WHERE id = ?', (row['id'],))
            out.append(row['key'])
        c.execute('UPDATE users SET coins = coins - ? WHERE name = ?', (total, me['name']))
        c.commit()
    return jsonify({'keys': out, 'total': total})

@app.route('/api/resellers', methods=['POST'])
def create_reseller():
    u, err = need('admin')
    if err:
        return err
    d = body()
    name = (d.get('name') or '').strip()
    pw = d.get('pass') or ''
    try:
        coins = max(0, int(float(d.get('coins') or 0)))
    except (TypeError, ValueError):
        coins = 0
    if not name or not pw:
        return jsonify({'error': 'Enter username and password.'}), 400
    with tx() as c:
        if c.execute('SELECT 1 FROM users WHERE lower(name) = lower(?)', (name,)).fetchone():
            return jsonify({'error': 'Username already exists.'}), 400
        c.execute('INSERT INTO users VALUES(?,?,?,?)', (name, generate_password_hash(pw), 'reseller', coins))
        c.commit()
    return jsonify({'ok': True})

@app.route('/api/resellers/<path:name>', methods=['DELETE'])
def delete_reseller(name):
    u, err = need('admin')
    if err:
        return err
    with tx() as c:
        if not c.execute("SELECT 1 FROM users WHERE name = ? AND role = 'reseller'", (name,)).fetchone():
            return jsonify({'error': 'Reseller not found.'}), 404
        c.execute('DELETE FROM users WHERE name = ?', (name,))
        c.execute('DELETE FROM prices WHERE reseller = ?', (name,))
        c.execute('DELETE FROM assigned WHERE owner = ?', (name,))
        c.execute('DELETE FROM sessions WHERE name = ?', (name,))
        c.commit()
    return jsonify({'ok': True})

@app.route('/api/prices', methods=['POST'])
def set_price():
    u, err = need('admin')
    if err:
        return err
    d = body()
    try:
        amount = int(float(d.get('amount')))
    except (TypeError, ValueError):
        return jsonify({'error': 'Enter a valid price.'}), 400
    if amount < 0 or d.get('product') not in PRODUCTS or d.get('duration') not in DURATIONS:
        return jsonify({'error': 'Enter a valid price.'}), 400
    with tx() as c:
        if not c.execute("SELECT 1 FROM users WHERE name = ? AND role = 'reseller'", (d.get('reseller'),)).fetchone():
            return jsonify({'error': 'Select a reseller.'}), 400
        c.execute('INSERT OR REPLACE INTO prices VALUES(?,?,?,?)',
                  (d['reseller'], d['product'], d['duration'], amount))
        c.commit()
    return jsonify({'ok': True})

@app.route('/api/coins', methods=['POST'])
def change_coins():
    u, err = need('admin')
    if err:
        return err
    d = body()
    try:
        amount = int(float(d.get('amount')))
    except (TypeError, ValueError):
        amount = 0
    if amount <= 0:
        return jsonify({'error': 'Select a reseller and enter a valid amount.'}), 400
    mode = d.get('mode')
    with tx() as c:
        r = c.execute("SELECT * FROM users WHERE name = ? AND role = 'reseller'", (d.get('reseller'),)).fetchone()
        if not r:
            return jsonify({'error': 'Select a reseller and enter a valid amount.'}), 400
        if mode == 'remove' and r['coins'] < amount:
            return jsonify({'error': 'Insufficient reseller balance.'}), 400
        delta = amount if mode == 'add' else -amount
        c.execute('UPDATE users SET coins = coins + ? WHERE name = ?', (delta, r['name']))
        c.commit()
    return jsonify({'ok': True})

if __name__ == '__main__':
    app.run(debug=True, port=5000)

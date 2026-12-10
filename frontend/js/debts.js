import {renderResource, createTransaction} from "./resource.js";
export const render = (container,state) => renderResource(container,state,{"title": "Debts & Loans", "prefixes": ["/debts"], "list": "/debts/", "page": "debts"});

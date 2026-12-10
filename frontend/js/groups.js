import {renderResource, createTransaction} from "./resource.js";
export const render = (container,state) => renderResource(container,state,{"title": "Groups", "prefixes": ["/groups", "/expenses", "/balances", "/smart-split"], "list": "/groups/", "page": "groups"});

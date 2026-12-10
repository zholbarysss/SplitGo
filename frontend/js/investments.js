import {renderResource, createTransaction} from "./resource.js";
export const render = (container,state) => renderResource(container,state,{"title": "Investments", "prefixes": ["/investments"], "list": "/investments/", "page": "investments"});

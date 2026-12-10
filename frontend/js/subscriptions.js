import {renderResource, createTransaction} from "./resource.js";
export const render = (container,state) => renderResource(container,state,{"title": "Subscriptions", "prefixes": ["/subscriptions"], "list": "/subscriptions/", "page": "subscriptions"});

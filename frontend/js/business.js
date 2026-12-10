import {renderResource, createTransaction} from "./resource.js";
export const render = (container,state) => renderResource(container,state,{"title": "Business Finance", "prefixes": ["/businesses", "/business-analytics"], "list": "/businesses/", "page": "businesses"});

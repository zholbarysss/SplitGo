import {renderResource, createTransaction} from "./resource.js";
export const render = (container,state) => renderResource(container,state,{"title": "Travel Finance", "prefixes": ["/travel"], "list": "/travel/", "page": "travel"});

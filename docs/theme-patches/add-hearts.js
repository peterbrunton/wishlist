// UK: mirror EU live heart placement. Card heart (icon only, on image) after price in every
// _product-card; labelled inline heart after buy-buttons in every _product-details.
const fs=require("fs"),path=require("path");
const T="shopify://apps/wishlist-2026/blocks/wishlist-icon/019c0fbd-0c4d-7620-a529-066116df7976";
const CARD={position:"image",image_bg_opacity:0};
const PDP={position:"inline",image_bg_opacity:90,alignment:"left",icon_size:20,icon_color:"",show_label:true,label_add_override:"Add to Wishlist",label_remove_override:"Remove from Wishlist"};
const isHeart=b=>b&&typeof b.type==="string"&&b.type.includes("/blocks/wishlist-icon/");
const dir=process.argv[2];const ok=/^(product|collection|list-collections|search|index)(\..+)?\.json$/;
let cards=0,pdps=0;const rep=[];
for(const f of fs.readdirSync(dir).filter(f=>ok.test(f))){
  const p=path.join(dir,f);const raw=fs.readFileSync(p,"utf8");const i=raw.indexOf("{");const j=JSON.parse(raw.slice(i));
  let c=0,d=0,miss=[];
  const walk=o=>{for(const [id,b] of Object.entries(o.blocks||{})){
    if(b.type==="_product-card"&&!Object.values(b.blocks||{}).some(isHeart)){
      b.blocks=b.blocks||{};b.block_order=b.block_order||[];b.blocks.wishlist_2026_wishlist_icon_card={type:T,settings:{...CARD}};
      const pr=b.block_order.find(x=>b.blocks[x]&&b.blocks[x].type==="price");
      if(pr)b.block_order.splice(b.block_order.indexOf(pr)+1,0,"wishlist_2026_wishlist_icon_card");else b.block_order.push("wishlist_2026_wishlist_icon_card");c++;}
    if(b.type==="_product-details"&&!Object.values(b.blocks||{}).some(isHeart)){
      const bb=(b.block_order||[]).find(x=>b.blocks[x]&&b.blocks[x].type==="buy-buttons");
      if(!bb)miss.push(id+" no buy-buttons");else{b.blocks.wishlist_2026_wishlist_icon_pdp={type:T,settings:{...PDP}};b.block_order.splice(b.block_order.indexOf(bb)+1,0,"wishlist_2026_wishlist_icon_pdp");d++;}}
    walk(b);}};
  for(const s of Object.values(j.sections||{}))walk(s);
  if(c||d){fs.writeFileSync(p,raw.slice(0,i)+JSON.stringify(j,null,2)+"\n");}
  cards+=c;pdps+=d;if(c||d||miss.length)rep.push(f.padEnd(44)+`cards ${c} pdp ${d}`+(miss.length?" MISSING: "+miss.join(","):""));
}
console.log(rep.join("\n"));console.log(`TOTAL card ${cards}, pdp ${pdps}, files ${rep.length}`);

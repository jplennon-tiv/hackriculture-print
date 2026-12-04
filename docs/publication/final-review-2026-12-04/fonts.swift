import Foundation
import AppKit
import CoreText
let root=URL(fileURLWithPath:FileManager.default.currentDirectoryPath)
let descriptors=CTFontManagerCreateFontDescriptorsFromURL(root.appendingPathComponent("public/fonts/richer-a-6.woff2") as CFURL) as! [CTFontDescriptor]
var box=CGRect(x:0,y:0,width:700,height:400)
let out=root.appendingPathComponent("tmp/pdfs/final-review-2026-12-04/Font-Donors.pdf")
let ctx=CGContext(out as CFURL,mediaBox:&box,nil)!
ctx.beginPDFPage(nil)
for (i,weight) in [400,500,600,700,800,900].enumerated(){
 let d=CTFontDescriptorCreateCopyWithVariation(descriptors[0],NSNumber(value:0x77676874),CGFloat(weight))
 let f=CTFontCreateWithFontDescriptor(d,10,nil)
 let s="ABCDEFGHIJKLMNOPQRSTUVWXYZ abcdefghijklmnopqrstuvwxyz 0123456789 .,;:!?–—-()[]/¼½¾’‘&%©"
 let line=CTLineCreateWithAttributedString(NSAttributedString(string:s,attributes:[NSAttributedString.Key(kCTFontAttributeName as String):f,.foregroundColor:NSColor.black]))
 ctx.textPosition=CGPoint(x:10,y:360-i*50);CTLineDraw(line,ctx)
}
ctx.endPDFPage();ctx.closePDF()

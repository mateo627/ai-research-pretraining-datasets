import Lean

/- Read byte-counted UTF-8 inputs. Parse only Lean headers. Never load their imports or elaborate commands. -/
open Lean

def main : IO Unit := do
  let stdin ← IO.getStdin
  let stdout ← IO.getStdout
  repeat
    let line ← stdin.getLine
    if line.isEmpty then break
    let some size := line.trimAscii.toString.toNat? | throw (IO.userError "invalid length")
    if size > 128 * 1024 * 1024 then throw (IO.userError "large input")
    let mut data := ByteArray.emptyWithCapacity size
    while data.size < size do
      let part ← stdin.read (size - data.size).toUSize
      if part.isEmpty then throw (IO.userError "unexpected EOF")
      data := data ++ part
    let some text := String.fromUTF8? data | throw (IO.userError "invalid UTF-8")
    let (stx, _, log) ← Parser.parseHeader (Parser.mkInputContext text "Input.lean")
    if log.hasErrors then throw (IO.userError "header parse error")
    let deps := Elab.headerToImports stx false
    let entries := deps.map fun x => Json.arr #[toJson x.module.toString, toJson x.isExported, toJson x.isMeta, toJson x.importAll]
    stdout.putStrLn (Json.arr entries).compress
    stdout.flush

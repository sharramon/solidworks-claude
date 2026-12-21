"""Check that Python can drive SolidWorks: type library, connection, enums, and (with --build) a small parametric box.
Run from anywhere:  python <this skill folder>/check_setup.py [--build]   (Claude: run it on first use on a machine, or after a swlib change)
--build makes a NEW untitled part (a 40 x 20 x 10 box driven by global variables), changes a global, checks the rebuild,
and closes that part without saving. It does not touch any other open document."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)                                   # swlib.py sits next to this file


def main():
    try:
        import swlib
    except ImportError as e:
        sys.exit(f"FAIL import: {e}\n  pip install -r requirements.txt  (pywin32, numpy)")
    except RuntimeError as e:
        sys.exit(f"FAIL type library: {e}\n  is SolidWorks installed? run SolidWorks once, then retry")
    print(f"ok   type library major {swlib.TLB_MAJOR} (SolidWorks {swlib.TLB_MAJOR + 1992})")
    sw = swlib.app()
    print(f"ok   connected: SolidWorks revision {sw.RevisionNumber()}, install {swlib.install_dir(sw)}")
    e = swlib.enum("swMoveRollbackBarTo_e", sw)
    assert e.get("swMoveRollbackBarToBeforeFeature") == 3, e
    print(f"ok   enums from swconst.tlb ({len(swlib._ENUMS)} enums)")
    if "--build" not in sys.argv:
        print("done (add --build to also build and edit a test part)"); return
    P = swlib.Part(sw, swlib.new_part(sw)); P.init_dims()
    P.var("BOX_W", 40); P.var("BOX_D", 20); P.var("BOX_H", 10)
    P.sketch("top", "Box"); P.rect((-20, 0, -10), (20, 0, 10), L={0: '"BOX_W"', 2: '"BOX_D"'})
    P.end_sketch(); st = P.end_dims()
    P.extrude("Box", "Box", 10); P.link_feature("Box", '"BOX_H"', value=10)
    P.rebuild(); v1 = P.volume_cm3()
    P.set_global("BOX_H", 15); v2 = P.volume_cm3()
    errs = P.rebuild_errors(); title = P.doc.GetTitle()
    sw.CloseDoc(title)
    ok = st == 3 and not errs and abs(v1 - 8.0) < 0.01 and abs(v2 - 12.0) < 0.01
    print(f"{'ok  ' if ok else 'FAIL'} test part: sketch status {st} (3 = fully defined), volume {v1:.2f} -> {v2:.2f} cm3 "
          f"(expect 8.00 -> 12.00), rebuild errors {errs}; closed '{title}' without saving")
    if not ok: sys.exit(1)


if __name__ == "__main__":
    main()

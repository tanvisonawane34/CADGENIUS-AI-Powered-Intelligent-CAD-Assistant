from pathlib import Path
import ezdxf


def analyze_dxf(file_path):
    """Analyze a DXF drawing and report basic validation issues."""

    file_path = Path(file_path)

    if not file_path.exists():
        return {"status": "error", "message": "File not found.", "issues": []}

    if file_path.suffix.lower() != ".dxf":
        return {
            "status": "error",
            "message": "Currently, only DXF files are supported.",
            "issues": []
        }

    try:
        doc = ezdxf.readfile(file_path)
        modelspace = doc.modelspace()

        entity_counts = {}
        issues = []
        seen_lines = set()
        duplicate_lines = 0
        line_groups = {}
        line_endpoints = []

        for entity in modelspace:
            entity_type = entity.dxftype()
            entity_counts[entity_type] = entity_counts.get(entity_type, 0) + 1

            if entity_type == "LINE":
                start = entity.dxf.start
                end = entity.dxf.end

                if start.isclose(end):
                    issues.append("Zero-length LINE entity detected.")

                point_a = tuple(round(value, 6) for value in start)
                point_b = tuple(round(value, 6) for value in end)
                line_key = tuple(sorted((point_a, point_b)))

                if line_key in seen_lines:
                    duplicate_lines += 1
                else:
                    seen_lines.add(line_key)

                length = math.dist(start_point, end_point)

                if length > 0.000001:
                    line_endpoints.extend((start_point, end_point))

                if length > 0.000001:
                    direction = tuple(
                        (end_point[i] - start_point[i]) / length
                        for i in range(3)
                    )

                    first_nonzero = next(
                        (v for v in direction if abs(v) > 0.000001), 1
                    )

                    if first_nonzero < 0:
                        direction = tuple(-v for v in direction)

                    projection = sum(
                        start_point[i] * direction[i] for i in range(3)
                    )

                    offset = tuple(
                        round(start_point[i] - projection * direction[i], 6)
                        for i in range(3)
                    )

                    group_key = (
                        tuple(round(v, 6) for v in direction) + offset
                    )

                    end_projection = sum(
                        end_point[i] * direction[i] for i in range(3)
                    )

                    interval = (
                        min(projection, end_projection),
                        max(projection, end_projection)
                    )

                    line_groups.setdefault(group_key, []).append(interval)

            elif entity_type in ("CIRCLE", "ARC"):
                if entity.dxf.radius <= 0:
                    issues.append(f"Invalid {entity_type} radius detected.")

        if duplicate_lines:
            issues.append(
                f"{duplicate_lines} duplicate LINE entities detected."
            )

        if duplicate_lines:
            issues.append(
                f"{duplicate_lines} duplicate LINE entities detected."
            )

        if duplicate_lines:
            issues.append(
                f"{duplicate_lines} duplicate LINE entities detected."
            )

        overlapping_lines = 0

        for intervals in line_groups.values():
            intervals.sort()

            if not intervals:
                continue

            furthest_start, furthest_end = intervals[0]

            for start, end in intervals[1:]:
                if (
                    start < furthest_end - 0.000001
                    and (
                        abs(start - furthest_start) > 0.000001
                        or abs(end - furthest_end) > 0.000001
                    )
                ):
                    overlapping_lines += 1

                if end > furthest_end:
                    furthest_start = start
                    furthest_end = end

        if overlapping_lines:
            issues.append(
                f"{overlapping_lines} partially overlapping LINE entities detected."
            )

        overlapping_lines = 0

        for intervals in line_groups.values():
            intervals.sort()

            if not intervals:
                continue

            furthest_start, furthest_end = intervals[0]

            for start, end in intervals[1:]:
                if (
                    start < furthest_end - 0.000001
                    and (
                        abs(start - furthest_start) > 0.000001
                        or abs(end - furthest_end) > 0.000001
                    )
                ):
                    overlapping_lines += 1

                if end > furthest_end:
                    furthest_start = start
                    furthest_end = end

        if duplicate_lines:
            issues.append(
                f"{duplicate_lines} duplicate LINE entities detected."
            )

        if overlapping_lines:
            issues.append(
                f"{overlapping_lines} partially overlapping LINE entities detected."
            )

        if not entity_counts:
            issues.append("The drawing contains no entities.")

        return {
            "status": "success",
            "message": "DXF analysis completed.",
            "total_entities": sum(entity_counts.values()),
            "entity_counts": entity_counts,
            "issues": issues
        }

    except Exception as error:
        return {
            "status": "error",
            "message": f"Could not analyze DXF: {error}",
            "issues": []
        }
import win32com.client
import math



def analyze_dwg(file_path):
    """Analyze DWG directly through AutoCAD 2022."""

    import pythoncom
    import time

    file_path = Path(file_path).resolve()

    if not file_path.exists():
        return {"status": "error", "message": "DWG file not found.", "issues": []}

    if file_path.suffix.lower() != ".dwg":
        return {"status": "error", "message": "Please select a DWG file.", "issues": []}

    doc = None
    initialized = False

    def retry(action):
        for attempt in range(30):
            try:
                return action()
            except pythoncom.com_error as error:
                if error.args[0] not in (-2147418111, -2147417846):
                    raise
                pythoncom.PumpWaitingMessages()
                time.sleep(0.5)

        raise RuntimeError("AutoCAD remained busy. Please try again.")

    try:
        pythoncom.CoInitialize()
        initialized = True

        acad = win32com.client.gencache.EnsureDispatch(
            "AutoCAD.Application.24.1"
        )
        acad.Visible = True

        doc = retry(
            lambda: acad.Documents.Open(str(file_path), True)
        )

        model = retry(lambda: doc.ModelSpace)
        total = retry(lambda: model.Count)

        entity_counts = {}
        issues = []
        seen_lines = set()
        duplicate_lines = 0
        line_groups = {}
        line_endpoints = []

        for index in range(total):
            entity = retry(lambda i=index: model.Item(i))

            # Read ObjectName before converting to a dynamic COM object.
            entity_type = retry(lambda: entity.ObjectName)

            entity_counts[entity_type] = (
                entity_counts.get(entity_type, 0) + 1
            )

            if entity_type == "AcDbLine":
                line = win32com.client.CastTo(entity, "IAcadLine")

                start_point = retry(lambda: tuple(line.StartPoint))
                end_point = retry(lambda: tuple(line.EndPoint))

                if math.dist(start_point, end_point) < 0.000001:
                    issues.append("Zero-length LINE entity detected.")

                point_a = tuple(round(v, 6) for v in start_point)
                point_b = tuple(round(v, 6) for v in end_point)
                line_key = tuple(sorted((point_a, point_b)))

                if line_key in seen_lines:
                    duplicate_lines += 1
                else:
                    seen_lines.add(line_key)

                length = math.dist(start_point, end_point)

                if length > 0.000001:
                    line_endpoints.extend((start_point, end_point))

                if length > 0.000001:
                    direction = tuple(
                        (end_point[i] - start_point[i]) / length
                        for i in range(3)
                    )

                    first_nonzero = next(
                        (v for v in direction if abs(v) > 0.000001), 1
                    )

                    if first_nonzero < 0:
                        direction = tuple(-v for v in direction)

                    projection = sum(
                        start_point[i] * direction[i] for i in range(3)
                    )

                    offset = tuple(
                        round(start_point[i] - projection * direction[i], 6)
                        for i in range(3)
                    )

                    group_key = (
                        tuple(round(v, 6) for v in direction) + offset
                    )

                    end_projection = sum(
                        end_point[i] * direction[i] for i in range(3)
                    )

                    interval = (
                        min(projection, end_projection),
                        max(projection, end_projection)
                    )

                    line_groups.setdefault(group_key, []).append(interval)

            elif entity_type == "AcDbCircle":
                circle = win32com.client.CastTo(entity, "IAcadCircle")
                radius = retry(lambda: circle.Radius)

                if radius <= 0:
                    issues.append("Invalid AcDbCircle radius detected.")

            elif entity_type == "AcDbArc":
                arc = win32com.client.CastTo(entity, "IAcadArc")
                radius = retry(lambda: arc.Radius)

                if radius <= 0:
                    issues.append("Invalid AcDbArc radius detected.")

        if duplicate_lines:
            issues.append(
                f"{duplicate_lines} duplicate LINE entities detected."
            )

        overlapping_lines = 0

        for intervals in line_groups.values():
            intervals.sort()

            if not intervals:
                continue

            furthest_start, furthest_end = intervals[0]

            for start, end in intervals[1:]:
                if (
                    start < furthest_end - 0.000001
                    and (
                        abs(start - furthest_start) > 0.000001
                        or abs(end - furthest_end) > 0.000001
                    )
                ):
                    overlapping_lines += 1

                if end > furthest_end:
                    furthest_start = start
                    furthest_end = end

        if overlapping_lines:
            issues.append(
                f"{overlapping_lines} partially overlapping LINE entities detected."
            )

        tolerance = 0.001
        endpoint_counts = {}

        for point in line_endpoints:
            key = tuple(round(value / tolerance) for value in point)
            endpoint_counts[key] = endpoint_counts.get(key, 0) + 1

        disconnected_endpoints = sum(
            1
            for point in line_endpoints
            if endpoint_counts[
                tuple(round(value / tolerance) for value in point)
            ] == 1
        )

        if disconnected_endpoints:
            issues.append(
                f"{disconnected_endpoints} unconnected LINE endpoints detected."
            )

        if not entity_counts:
            issues.append("The drawing contains no entities.")

        return {
            "status": "success",
            "message": "DWG analysis completed.",
            "total_entities": sum(entity_counts.values()),
            "entity_counts": entity_counts,
            "issues": issues
        }

    except Exception as error:
        import traceback
        traceback.print_exc()

        return {
            "status": "error",
            "message": f"Could not analyze DWG: {repr(error)}",
            "issues": []
        }

    finally:
        if doc is not None:
            try:
                retry(lambda: doc.Close(False))
            except Exception:
                pass

        if initialized:
            pythoncom.CoUninitialize()

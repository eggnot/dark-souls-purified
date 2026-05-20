import os
import sys
import shutil
import xml.etree.ElementTree as ET

def indent(elem, level=0):
    """Helper to format XML output."""
    i = "\n" + level * "  "
    if len(elem):
        if not elem.text or not elem.text.strip():
            elem.text = i + "  "
        if not elem.tail or not elem.tail.strip():
            elem.tail = i
        for elem in elem:
            indent(elem, level + 1)
        if not elem.tail or not elem.tail.strip():
            elem.tail = i
    else:
        if level and (not elem.tail or not elem.tail.strip()):
            elem.tail = i

def get_map_paths(map_name, ai_id, filenames=None):
    """Helper to generate paths for a specific map and AI ID."""
    base_dir = f"{map_name}-luabnd-dcx"
    yabber_xml = os.path.join(base_dir, "_witchy-bnd3.xml")

    if filenames is None:
        filenames = []
        if os.path.exists(yabber_xml):
            try:
                tree = ET.parse(yabber_xml)
                files_node = tree.getroot().find('files')
                if files_node is not None:
                    for f_node in files_node.findall('file'):
                        p_node = f_node.find('path')
                        if p_node is not None and p_node.text:
                            fname = os.path.basename(p_node.text.replace('\\', '/'))
                            if fname.startswith(f"{ai_id}_") and fname.endswith(".lua"):
                                filenames.append(fname)
            except Exception:
                pass

    lua_dir = os.path.join(base_dir, "ai", "out", "bin")
    return {
        "base": base_dir,
        "yabber_xml": yabber_xml,
        "gnl_xml": os.path.join(base_dir, f"{map_name}.luagnl.xml"),
        "info_xml": os.path.join(base_dir,f"{map_name}.luainfo.xml"),
        "lua_dir": lua_dir,
        "lua_files": [os.path.join(lua_dir, f) for f in filenames],
        "filenames": filenames
    }

def copy_ai(src_map, ai_id, dst_map):
    src = get_map_paths(src_map, ai_id)

    # 1. Validation Check
    errors = []
    if not src["filenames"]:
        errors.append(f"No AI script files found for ID {ai_id} in {src['yabber_xml']}")

    for f in [src["yabber_xml"], src["gnl_xml"], src["info_xml"]] + src["lua_files"]:
        if not os.path.exists(f):
            errors.append(f"Source file missing: {f}")

    dst = get_map_paths(dst_map, ai_id, filenames=src["filenames"])
    for f in [dst["yabber_xml"], dst["gnl_xml"], dst["info_xml"]]:
        if not os.path.exists(f):
            errors.append(f"Destination file missing: {f}")
    
    if errors:
        print("Operation aborted. Requirements not met:")
        for err in errors: print(f"  - {err}")
        return

    # 2. Copy Lua files
    os.makedirs(dst["lua_dir"], exist_ok=True)
    for i in range(len(src["lua_files"])):
        s_file, d_file = src["lua_files"][i], dst["lua_files"][i]
        if os.path.exists(d_file):
            print(f"File already exists in destination, skipping copy: {dst['filenames'][i]}")
        else:
            shutil.copy2(s_file, d_file)
            print(f"Copied Lua file: {dst['filenames'][i]}")

    # 3. Update XMLs
    update_yabber_xml(src["yabber_xml"], dst["yabber_xml"], src["filenames"])
    update_map_xml(src["gnl_xml"], dst["gnl_xml"], ai_id)
    update_map_xml(src["info_xml"], dst["info_xml"], ai_id)

def delete_ai(map_name, ai_id):
    paths = get_map_paths(map_name, ai_id)
    print(f"Starting deletion of AI {ai_id} from {map_name}...")

    # Remove from XMLs
    remove_from_yabber_xml(paths["yabber_xml"], paths["filenames"])
    remove_from_map_xml(paths["gnl_xml"], ai_id)
    remove_from_map_xml(paths["info_xml"], ai_id)

    # Remove Lua files
    for f in paths["lua_files"]:
        if os.path.exists(f):
            os.remove(f)
            print(f"Deleted file: {os.path.basename(f)}")
        else:
            print(f"File not found, skipping: {os.path.basename(f)}")

def update_yabber_xml(src_xml, dst_xml, filenames):
    src_tree = ET.parse(src_xml)
    dst_tree = ET.parse(dst_xml)
    dst_root = dst_tree.getroot()
    dst_files = dst_root.find('files')
    if dst_files is None: return

    def get_id(node):
        id_node = node.find('id')
        return int(id_node.text) if id_node is not None and id_node.text else 0

    existing_paths = [f.find('path').text for f in dst_files.findall('file') if f.find('path') is not None]
    existing_ids = {get_id(f) for f in dst_files.findall('file')}

    added_count = 0
    found_in_src = False
    for file_node in src_tree.getroot().find('files').findall('file'):
        path_node = file_node.find('path')
        if path_node is None: continue
        path_text = path_node.text
        
        if any(fname in path_text for fname in filenames):
            found_in_src = True
            if path_text in existing_paths:
                print(f"Entry {path_text} already exists in destination")
                continue
            
            new_id = get_id(file_node)
            if new_id in existing_ids:
                orig_id = new_id
                while new_id in existing_ids:
                    new_id += 1
                print(f"ID collision: {orig_id} in use. Assigned {new_id} to {path_text}")

            new_node = ET.fromstring(ET.tostring(file_node))
            id_node = new_node.find('id')
            if id_node is not None:
                id_node.text = str(new_id)

            inserted = False
            for i, child in enumerate(dst_files):
                if child.tag == 'file' and get_id(child) > new_id:
                    dst_files.insert(i, new_node)
                    inserted = True
                    break
            if not inserted:
                dst_files.append(new_node)

            print(f"Added {path_text} to destination with ID {new_id}")
            existing_ids.add(new_id)
            existing_paths.append(path_text)
            added_count += 1

    if not found_in_src:
        print(f"Warning: No BND file entries for AI files matching {filenames} found in source")

    if added_count > 0:
        indent(dst_root)
        dst_tree.write(dst_xml, encoding='utf-8', xml_declaration=True)

def remove_from_yabber_xml(xml_path, filenames):
    if not os.path.exists(xml_path): return
    tree = ET.parse(xml_path)
    root = tree.getroot()
    files_node = root.find('files')
    removed = False
    for file_node in files_node.findall('file'):
        path_text = file_node.find('path').text
        if any(fname in path_text for fname in filenames):
            files_node.remove(file_node)
            print(f"Removed {path_text} from {os.path.basename(xml_path)}")
            removed = True
    if removed:
        indent(root)
        tree.write(xml_path, encoding='utf-8', xml_declaration=True)

def update_map_xml(src_xml, dst_xml, ai_id):
    src_tree = ET.parse(src_xml)
    dst_tree = ET.parse(dst_xml)
    src_root = src_tree.getroot()
    dst_root = dst_tree.getroot()
    
    # Determine the correct tag based on file type
    tag = 'global' if 'luagnl' in src_xml else 'goal'
    
    added_count = 0
    found_in_src = False

    # Find appropriate container in destination (e.g., <globals>)
    dst_container = dst_root.find(f".//{tag}/..")
    if dst_container is None:
        dst_container = dst_root

    for elem in src_root.iter(tag):
        # Extract name: prioritize text, then child <name> tag, then attribute
        name = (elem.text or "").strip()
        if not name:
            name_child = elem.find('name')
            name = (name_child.text if name_child is not None else "").strip()
        if not name:
            name = (elem.get('name') or "").strip()
            
        attr_id = (elem.get('id') or "").strip()
        is_match = (ai_id and name and str(ai_id) in name) or (ai_id and str(ai_id) == attr_id)

        if is_match:
            found_in_src = True
            display_name = name if name else f"[ID: {attr_id}]"
            
            # Check for existing in destination
            exists = False
            for dst_elem in dst_root.iter(tag):
                dst_name = (dst_elem.text or "").strip()
                if not dst_name:
                    d_name_child = dst_elem.find('name')
                    dst_name = (d_name_child.text if d_name_child is not None else "").strip()
                if not dst_name:
                    dst_name = (dst_elem.get('name') or "").strip()
                dst_attr_id = (dst_elem.get('id') or "").strip()
                
                if dst_name == name and dst_attr_id == attr_id:
                    print(f"AI entry '{display_name}' already exists in {os.path.basename(dst_xml)}")
                    exists = True
                    break
            
            if not exists:
                dst_container.append(ET.fromstring(ET.tostring(elem)))
                added_count += 1
                print(f"Added AI entry '{display_name}' to {os.path.basename(dst_xml)}")

    if not found_in_src:
        print(f"Warning: No <{tag}> entries for AI ID {ai_id} found in source {os.path.basename(src_xml)}")

    if added_count > 0:
        indent(dst_root)
        dst_tree.write(dst_xml, encoding='utf-8', xml_declaration=True)

def remove_from_map_xml(xml_path, ai_id):
    if not os.path.exists(xml_path): return
    tree = ET.parse(xml_path)
    root = tree.getroot()
    tag = 'global' if 'luagnl' in xml_path else 'goal'
    
    removed = False
    parent_map = {c: p for p in root.iter() for c in p}
    to_remove = []
    
    for elem in root.iter(tag):
        name = (elem.text or "").strip()
        if not name:
            name_child = elem.find('name')
            name = (name_child.text if name_child is not None else "").strip()
        if not name:
            name = (elem.get('name') or "").strip()
        attr_id = (elem.get('id') or "").strip()

        if (ai_id and name and str(ai_id) in name) or (ai_id and str(ai_id) == attr_id):
            to_remove.append(elem)
            
    for elem in to_remove:
        parent = parent_map.get(elem)
        if parent is not None:
            rem_name = (elem.text or "").strip()
            if not rem_name:
                r_name_child = elem.find('name')
                rem_name = (r_name_child.text if r_name_child is not None else "").strip()
            display_name = rem_name if rem_name else f"[ID: {elem.get('id', '???')}]"
            parent.remove(elem)
            print(f"Removed AI entry '{display_name}' from {os.path.basename(xml_path)}")
            removed = True

    if removed:
        indent(root)
        tree.write(xml_path, encoding='utf-8', xml_declaration=True)

if __name__ == "__main__":
    if len(sys.argv) == 4 and sys.argv[3] == "--delete":
        delete_ai(sys.argv[2], sys.argv[1])
    elif len(sys.argv) == 4:
        copy_ai(sys.argv[3], sys.argv[1], sys.argv[2])
    else:
        print("Usage:")
        print("  Copy:   python copyAI.py <ai_id> <dst_map> <src_map>")
        print("  Delete: python copyAI.py <ai_id> <map_name> --delete")
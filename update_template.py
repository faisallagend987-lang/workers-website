# update_template.py - Fix workers.html template
import os

def fix_template():
    template_path = 'templates/workers.html'
    
    if not os.path.exists(template_path):
        print(f"❌ File not found: {template_path}")
        return False
    
    # Read current content
    with open(template_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Find and remove hardcoded workers section
    # Look for: <!-- Workers Grid --> to <!-- Payment Modal -->
    start_marker = '<!-- Workers Grid -->'
    end_marker = '<!-- Payment Modal -->'
    
    start_pos = content.find(start_marker)
    end_pos = content.find(end_marker)
    
    if start_pos != -1 and end_pos != -1:
        # Extract the part to replace
        before = content[:start_pos + len(start_marker)]
        after = content[end_pos:]
        
        # New dynamic content
        new_section = '''
            <div class="workers-grid" id="workers-grid">
                {% if workers %}
                    {% for worker in workers %}
                    <div class="worker-card" data-skill="{{ worker.skill|lower }}" data-area="{{ worker.area|lower|replace(' ', '-') }}">
                        <div class="worker-header">
                            <div class="worker-avatar {{ worker.skill|lower|replace(' ', '-') }}">
                                {% if worker.skill == "Plumber" %}<i class="fas fa-faucet"></i>
                                {% elif worker.skill == "Electrician" %}<i class="fas fa-bolt"></i>
                                {% elif worker.skill == "Painter" %}<i class="fas fa-paint-roller"></i>
                                {% elif worker.skill == "Carpenter" %}<i class="fas fa-hammer"></i>
                                {% elif worker.skill == "AC Repair" %}<i class="fas fa-wind"></i>
                                {% elif worker.skill == "Cleaner" %}<i class="fas fa-soap"></i>
                                {% else %}<i class="fas fa-user-hard-hat"></i>{% endif %}
                            </div>
                            <div class="worker-info">
                                <h3 class="worker-name">{{ worker.name }}</h3>
                                <div class="worker-meta">
                                    <span class="worker-skill"><i class="fas fa-tools"></i> {{ worker.skill }}</span>
                                    <span class="worker-area"><i class="fas fa-map-marker-alt"></i> {{ worker.area }}</span>
                                </div>
                            </div>
                        </div>
                        <div class="phone-section">
                            <div class="phone-label"><i class="fas fa-phone"></i> Contact Number:</div>
                            <div class="phone-number locked">
                                <span class="masked-number">**********</span>
                                <i class="fas fa-lock lock-icon"></i>
                            </div>
                        </div>
                        <button class="unlock-btn" data-worker-id="{{ worker.id }}">
                            <i class="fas fa-unlock-alt"></i> Unlock Contact @ ₹99
                        </button>
                    </div>
                    {% endfor %}
                {% else %}
                    <div class="no-workers" style="grid-column: 1 / -1; text-align: center; padding: 80px 20px;">
                        <i class="fas fa-users-slash" style="font-size: 4rem; color: #ddd; margin-bottom: 20px;"></i>
                        <h3 style="color: #555;">No Workers Available</h3>
                        <p style="color: #777;">Database is clean. Add workers via admin panel.</p>
                    </div>
                {% endif %}
            </div>
        '''
        
        # Create new content
        new_content = before + new_section + after
        
        # Backup original
        backup_path = template_path + '.backup'
        with open(backup_path, 'w', encoding='utf-8') as f:
            f.write(content)
        
        # Write updated content
        with open(template_path, 'w', encoding='utf-8') as f:
            f.write(new_content)
        
        print("✅ Template updated successfully!")
        print(f"📁 Backup saved as: {backup_path}")
        return True
    
    else:
        print("❌ Could not find workers grid section")
        return False

if __name__ == '__main__':
    print("🔄 Updating workers.html template...")
    if fix_template():
        print("\n👉 Next steps:")
        print("   1. Clear browser cache (Ctrl+Shift+Delete)")
        print("   2. Restart Flask app")
        print("   3. Visit: http://127.0.0.1:5000/workers")
    else:
        print("\n⚠️  Update failed. Manual edit required.")